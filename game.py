# file: game.py
import os
os.environ['SDL_VIDEO_CENTERED'] = '1'  # บังคับให้หน้าต่างเกมเด้งขึ้นมาอยู่กลางจอ
import pgzrun
import random
import pygame

# ขนาดหน้าต่างเกม
WIDTH = 800
HEIGHT = 480
TITLE = "NYAN NYAN CAFE CATCH"

def find_image_path(base_name):
    for ext in ['.png', '.jpg', '.jpeg', '.webp', '.PNG', '.JPG']:
        path = f"images/{base_name}{ext}"
        if os.path.exists(path):
            return path
    return None

def load_and_scale(base_name, target_height=None, size=None):
    path = find_image_path(base_name)
    if not path:
        return None
    
    img = pygame.image.load(path)
    
    if size:
        return pygame.transform.scale(img, size)
        
    surf = pygame.Surface(img.get_size(), pygame.SRCALPHA)
    surf.blit(img, (0, 0))
    
    bg = surf.get_at((0, 0))
    if bg.a > 0:
        w, h = surf.get_size()
        for x in range(w):
            for y in range(h):
                r, g, b, a = surf.get_at((x, y))
                if abs(r - bg.r) < 20 and abs(g - bg.g) < 20 and abs(b - bg.b) < 20:
                    surf.set_at((x, y), (0, 0, 0, 0))
                    
    rect = surf.get_bounding_rect()
    if rect.width > 0 and rect.height > 0:
        surf = surf.subsurface(rect).copy()
        
    w, h = surf.get_size()
    scale = target_height / h
    return pygame.transform.scale(surf, (int(w * scale), target_height))

# โหลดพื้นหลังร้านขนมหวาน + แผ่นฟิลเตอร์สีขาวให้อ่อนลง
background_img = load_and_scale('background', size=(WIDTH, HEIGHT))
soft_bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
soft_bg.fill((255, 255, 255, 100))

# สร้าง Actor ตัวละครและไอเทม
player = Actor('cat', (WIDTH // 2, HEIGHT - 70))
coins = Actor('coin', (WIDTH // 2, 60))

cat_img = load_and_scale('cat', 115)
heart_img = load_and_scale('heart', 30)

# สร้างรูปหัวใจสีเทาจากรูปหัวใจเดิมอัตโนมัติ (ไว้โชว์ตอนพลังชีวิตลด)
heart_gray_img = None
if heart_img:
    heart_gray_img = pygame.transform.grayscale(heart_img)
    heart_gray_img.set_alpha(150)

# ของตก
item_configs = [
    ('coin', 65),    # แก้วน้ำ
    ('item1', 70),   # ขวดโหลน้ำชมพู
    ('item2', 75),   # ถ้วยชาแมว
    ('item3', 76),   # แก้วน้ำปั่นวิปครีม
    ('item4', 66),   # จานคุกกี้
]

item_images = []
for name, height in item_configs:
    loaded = load_and_scale(name, height)
    if loaded is not None:
        item_images.append(loaded)

current_item = random.choice(item_images)

score = 0
level = 1
MAX_LEVEL = 10
lives = 5
game_state = "START"  # สถานะเกม: "START" (หน้าแรก), "PLAYING" (กำลังเล่น), "GAME_OVER" (จบเกม)
level_up_timer = 0

# กรอบปุ่มกด (จัดปุ่มเริ่มเกมมาฝั่งซ้ายให้สมดุลกับน้องแมวฝั่งขวา)
start_btn = Rect((125, HEIGHT // 2 + 15), (270, 56))
restart_btn = Rect((WIDTH // 2 - 125, HEIGHT // 2 + 85), (250, 52))

# ฟังก์ชันสร้างตัวหนังสือสไตล์พิกเซล
def draw_pixel_text(text, pos, size, color=(255, 255, 255), shadow_color=(110, 45, 45), center=False):
    font = pygame.font.SysFont("verdana", 26, bold=True)
    
    outline_surf = font.render(text, False, shadow_color)
    text_surf = font.render(text, False, color)
    
    sw, sh = text_surf.get_size()
    scale = size / 26
    new_size = (int(sw * scale), int(sh * scale))
    
    outline_pixel = pygame.transform.scale(outline_surf, new_size)
    text_pixel = pygame.transform.scale(text_surf, new_size)
    
    if center:
        rect = text_pixel.get_rect(center=pos)
        x, y = rect.x, rect.y
    else:
        x, y = pos[0], pos[1]
        
    offsets = [(-2, 0), (2, 0), (0, -2), (0, 2), (3, 3)]
    for dx, dy in offsets:
        screen.blit(outline_pixel, (x + dx, y + dy))
        
    screen.blit(text_pixel, (x, y))

def spawn_new_item():
    global current_item
    coins.x = random.randint(70, WIDTH - 70)
    coins.y = 60
    current_item = random.choice(item_images)

# ฟังก์ชันเริ่มเกม / รีเซ็ตค่าทั้งหมดเพื่อเล่นรอบใหม่
def start_or_reset_game():
    global score, level, lives, game_state, level_up_timer
    score = 0
    level = 1
    lives = 5
    game_state = "PLAYING"
    level_up_timer = 0
    player.x = WIDTH // 2
    spawn_new_item()
    sounds.startgame.play()

def on_key_down(key):
    if key == keys.F11:
        pygame.display.toggle_fullscreen()
    elif game_state in ("START", "GAME_OVER") and (key == keys.SPACE or key == keys.RETURN):
        start_or_reset_game()

def on_mouse_down(pos):
    if game_state == "START" and start_btn.collidepoint(pos):
        start_or_reset_game()
    elif game_state == "GAME_OVER" and restart_btn.collidepoint(pos):
        start_or_reset_game()

def draw():
    if background_img:
        screen.blit(background_img, (0, 0))
        screen.blit(soft_bg, (0, 0))
    else:
        screen.fill((255, 228, 235))
    
    if game_state == "START":
        # น้องแมวตัวเดิมยืนต้อนรับอยู่ทางฝั่งขวา
        if cat_img:
            screen.blit(cat_img, cat_img.get_rect(center=(WIDTH - 190, HEIGHT - 70)))
            
        # ชื่อเกม 2 บรรทัด จัดวางทางฝั่งซ้าย
        draw_pixel_text("NYAN NYAN", (260, HEIGHT // 2 - 120), size=52, color=(255, 182, 193), shadow_color=(110, 45, 45), center=True)
        draw_pixel_text("CAFE CATCH!", (260, HEIGHT // 2 - 60), size=48, color=(255, 235, 140), shadow_color=(110, 45, 45), center=True)
        
        # ปุ่ม START GAME
        screen.draw.filled_rect(start_btn, (255, 182, 193))
        screen.draw.rect(start_btn, (110, 45, 45))
        draw_pixel_text("START GAME", start_btn.center, size=30, color=(255, 255, 255), shadow_color=(110, 45, 45), center=True)
        
        # คำแนะนำปุ่มบังคับ
        draw_pixel_text("Use LEFT / RIGHT Arrows", (260, HEIGHT // 2 + 95), size=19, color=(255, 255, 255), shadow_color=(110, 45, 45), center=True)

    elif game_state == "PLAYING":
        # 1. กล่องคะแนน (ซ้ายบน)
        screen.draw.filled_rect(Rect((12, 12), (215, 42)), (255, 182, 193))
        screen.draw.rect(Rect((12, 12), (215, 42)), (160, 90, 70))
        draw_pixel_text(f"Score: {score}", (25, 11), size=32)
        
        # 2. กล่องเลเวล (ตรงกลางด้านบน)
        screen.draw.filled_rect(Rect((WIDTH // 2 - 80, 12), (160, 42)), (255, 235, 170))
        screen.draw.rect(Rect((WIDTH // 2 - 80, 12), (160, 42)), (160, 90, 70))
        
        lv_label = f"Lv.{level} MAX" if level == MAX_LEVEL else f"Lv.{level}"
        lv_color = (235, 80, 100) if level == MAX_LEVEL else (255, 120, 140)
        draw_pixel_text(lv_label, (WIDTH // 2, 31), size=28, color=lv_color, shadow_color=(120, 60, 40), center=True)
        
        # 3. กล่องหัวใจพลังชีวิต (ขวาบน)
        screen.draw.filled_rect(Rect((WIDTH - 195, 12), (183, 42)), (255, 182, 193))
        screen.draw.rect(Rect((WIDTH - 195, 12), (183, 42)), (160, 90, 70))
        
        for i in range(5):
            pos = (WIDTH - 186 + (i * 34), 18)
            if i < lives:
                if heart_img:
                    screen.blit(heart_img, pos)
            else:
                if heart_gray_img:
                    screen.blit(heart_gray_img, pos)
        
        # วาดตัวละครและไอเทม
        if cat_img:
            screen.blit(cat_img, cat_img.get_rect(center=(player.x, player.y)))
        screen.blit(current_item, current_item.get_rect(center=(coins.x, coins.y)))
        
        # ข้อความแจ้งเตือน LEVEL UP! / MAX LEVEL! กลางหน้าจอ
        if level_up_timer > 0:
            alert_text = f"MAX LEVEL! (Lv.{MAX_LEVEL})" if level == MAX_LEVEL else f"LEVEL UP! (Lv.{level})"
            draw_pixel_text(alert_text, (WIDTH // 2, HEIGHT // 2 - 30), size=48, color=(255, 240, 120), shadow_color=(160, 60, 80), center=True)
            
    elif game_state == "GAME_OVER":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((40, 20, 20, 160))
        screen.blit(overlay, (0, 0))
        
        draw_pixel_text("GAME OVER", (WIDTH // 2, HEIGHT // 2 - 80), size=80, color=(255, 182, 193), shadow_color=(110, 45, 45), center=True)
        lv_end = f"Lv.{level} MAX" if level == MAX_LEVEL else f"Lv.{level}"
        draw_pixel_text(f"Total Score: {score}  ({lv_end})", (WIDTH // 2, HEIGHT // 2 + 5), size=36, color=(255, 255, 255), shadow_color=(80, 40, 40), center=True)
        
        # ปุ่ม PLAY AGAIN
        screen.draw.filled_rect(restart_btn, (255, 182, 193))
        screen.draw.rect(restart_btn, (110, 45, 45))
        draw_pixel_text("PLAY AGAIN", restart_btn.center, size=28, color=(255, 255, 255), shadow_color=(110, 45, 45), center=True)
        draw_pixel_text("Press SPACE or Click to Restart", (WIDTH // 2, HEIGHT // 2 + 160), size=20, color=(255, 235, 170), shadow_color=(80, 40, 40), center=True)

def update():
    global score, level, lives, game_state, level_up_timer
    
    # ทำงานเฉพาะตอนกำลังเล่นอยู่เท่านั้น
    if game_state != "PLAYING":
        return
        
    if level_up_timer > 0:
        level_up_timer -= 1
    
    if lives > 0:
        new_level = min((score // 5) + 1, MAX_LEVEL)
        if new_level > level:
            level = new_level
            level_up_timer = 75
            if level == MAX_LEVEL:
                sounds.maxlevel.play()
            else:
                sounds.levelup.play()
                
        fall_speed = 3.5 + ((level - 1) * 0.7)
        cat_speed = 7.5 + ((level - 1) * 0.5)
        
        if keyboard.left:
            player.x -= cat_speed
        if keyboard.right:
            player.x += cat_speed
            
        if player.x < 55:
            player.x = 55
        if player.x > WIDTH - 55:
            player.x = WIDTH - 55
            
        coins.y += fall_speed
        if coins.y > HEIGHT:
            spawn_new_item()
            lives -= 1
            if lives > 0:
                sounds.hit.play()
            
        cat_rect = cat_img.get_rect(center=(player.x, player.y))
        coin_rect = current_item.get_rect(center=(coins.x, coins.y))
        
        if cat_rect.colliderect(coin_rect):
            score += 1
            spawn_new_item()
            sounds.getcoin.play()
            
    elif lives == 0:
        game_state = "GAME_OVER"
        sounds.gameover.play()
        lives = -1

pgzrun.go()