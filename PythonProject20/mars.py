import pygame
import random
import time
import math

pygame.init()

WIDTH, HEIGHT = 1200, 800
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Марсианская колония")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (120, 120, 120)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
DARK_GRAY = (40, 40, 40)

font = pygame.font.SysFont("Arial", 28)
large_font = pygame.font.SysFont("Arial", 64)
small_font = pygame.font.SysFont("Arial", 22)

try:
    menu_bg = pygame.image.load("img.png")
    menu_bg = pygame.transform.scale(menu_bg, (WIDTH, HEIGHT))
    game_bg = pygame.image.load("img_1.png")
    game_bg = pygame.transform.scale(game_bg, (WIDTH, HEIGHT))
    alien_img = pygame.image.load("alien.png")
    alien_img = pygame.transform.scale(alien_img, (40, 40))
    human_img = pygame.image.load("human.png")
    human_img = pygame.transform.scale(human_img, (40, 40))
    house_img = pygame.image.load("house.png")
    house_img = pygame.transform.scale(house_img, (80, 80))
    drill_img = pygame.image.load("drill.png")
    drill_img = pygame.transform.scale(drill_img, (80, 80))
    battery_img = pygame.image.load("battery.png")
    battery_img = pygame.transform.scale(battery_img, (80, 80))
except:
    pass

btn_easy = pygame.Rect(450, 200, 300, 60)
btn_hard = pygame.Rect(450, 280, 300, 60)
btn_insane = pygame.Rect(450, 360, 300, 60)
how_to_button = pygame.Rect(450, 460, 300, 60)
exit_button = pygame.Rect(450, 540, 300, 60)

house_button = pygame.Rect(20, 100, 80, 80)
drill_button = pygame.Rect(20, 220, 80, 80)
battery_button = pygame.Rect(20, 340, 80, 80)


def reset_game():
    global money, houses, drills, batteries, wires, aliens, humans, game_over, started
    money = 1000
    houses, drills, batteries, wires, humans = [], [], [], [], []
    aliens = []
    for i in range(10):
        aliens.append(Alien(random.randint(250, 1000), random.randint(100, 700)))
    game_over = False
    started = False


class Alien:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.target_x, self.target_y = random.randint(200, 1000), random.randint(100, 700)
        self.speed = 2
        self.attack_cooldown = 0
        self.offset_y = 0

    def move(self, targets):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            self.offset_y = -10
        else:
            self.offset_y = 0
            nearest_human = None
            min_dist = 9999
            for h in targets:
                dist = math.hypot(self.x - h.x, self.y - h.y)
                if dist < min_dist: min_dist, nearest_human = dist, h

            if nearest_human and min_dist < 300:
                if min_dist < 15:
                    nearest_human.hp -= 10
                    self.attack_cooldown = 20
                else:
                    dx, dy = nearest_human.x - self.x, nearest_human.y - self.y
                    dist = math.hypot(dx, dy)
                    self.x += (dx / dist) * self.speed
                    self.y += (dy / dist) * self.speed
            else:
                if abs(self.x - self.target_x) < 5 and abs(self.y - self.target_y) < 5:
                    self.target_x, self.target_y = random.randint(200, 1000), random.randint(100, 700)
                dx, dy = self.target_x - self.x, self.target_y - self.y
                dist = math.hypot(dx, dy)
                if dist != 0:
                    self.x += (dx / dist) * self.speed
                    self.y += (dy / dist) * self.speed

    def draw(self):
        window.blit(alien_img, (self.x, self.y + self.offset_y))


class Human:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.hp = 100
        self.speed = 1.2
        self.target_build = None

    def move(self, all_buildings, alien_list):
        if len(humans) > len(alien_list) and all_buildings:
            if not self.target_build or self.target_build not in all_buildings:
                self.target_build = random.choice(all_buildings)
            tx, ty = self.target_build.rect.center
            dx, dy = tx - self.x, ty - self.y
            dist = math.hypot(dx, dy)
            if dist < 20:
                if random.random() < 0.01:
                    if self.target_build in houses:
                        houses.remove(self.target_build)
                    elif self.target_build in drills:
                        drills.remove(self.target_build)
                    elif self.target_build in batteries:
                        batteries.remove(self.target_build)
                    self.target_build = None
            elif dist != 0:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
        else:
            self.x += random.choice([-1, 0, 1])
            self.y += random.choice([-1, 0, 1])

    def draw(self):
        window.blit(human_img, (self.x, self.y))
        pygame.draw.rect(window, RED, (self.x, self.y - 5, 40 * (self.hp / 100), 4))


class Building:
    def __init__(self, x, y, image, cost, name):
        self.rect = pygame.Rect(x, y, 80, 80)
        self.image, self.cost, self.name = image, cost, name
        self.start_time = time.time()
        self.ready, self.powered = False, False

    def update(self):
        if time.time() - self.start_time >= 30: self.ready = True

    def draw(self):
        self.update()
        if not self.ready:
            pygame.draw.rect(window, GRAY, self.rect)
            timer = int(30 - (time.time() - self.start_time))
            text = font.render(str(max(0, timer)), True, WHITE)
            window.blit(text, (self.rect.x + 25, self.rect.y + 25))
        else:
            window.blit(self.image, self.rect.topleft)
            color = GREEN if self.powered else RED
            pygame.draw.circle(window, color, (self.rect.centerx, self.rect.y - 10), 8)


money = 1000
houses, drills, batteries, wires, aliens, humans = [], [], [], [], [], []
selected_build = None
selected_battery = None
menu = True
how_to_mode = False
game_over = False
started = False
running = True

human_wave_size = 5
difficulty_step = 5
last_income = time.time()
last_human_spawn = time.time()

for i in range(10):
    aliens.append(Alien(random.randint(250, 1000), random.randint(100, 700)))

while running:
    if menu:
        window.blit(menu_bg, (0, 0))
        if not how_to_mode:
            pygame.draw.rect(window, GREEN, btn_easy)
            pygame.draw.rect(window, RED, btn_hard)
            pygame.draw.rect(window, DARK_GRAY, btn_insane)
            pygame.draw.rect(window, GRAY, how_to_button)
            pygame.draw.rect(window, GRAY, exit_button)
            window.blit(font.render("Нормально", True, BLACK), (520, 215))
            window.blit(font.render("Сложно", True, WHITE), (540, 295))
            window.blit(font.render("НЕВОЗМОЖНО", True, RED), (510, 375))
            window.blit(font.render("Как играть", True, BLACK), (530, 475))
            window.blit(font.render("Выйти", True, BLACK), (555, 555))
        else:
            pygame.draw.rect(window, BLACK, (150, 50, 900, 700))
            pygame.draw.rect(window, WHITE, (150, 50, 900, 700), 2)
            rules = [
                "ПОЛНОЕ РУКОВОДСТВО ПО ВЫЖИВАНИЮ НА МАРСЕ:",
                "",
                "1. СТРОИТЕЛЬСТВО:",
                "- ДОМ (200$): Увеличивает популяцию на 2 пришельца. Они защищают базу.",
                "- БУР (300$): Добывает 5$ в секунду. Для работы требует 2 рабочих и питание.",
                "- БАТАРЕЯ (100$): Источник энергии для ваших буров.",
                "",
                "2. ЭНЕРГОСЕТЬ:",
                "- Нажмите ПКМ на БАТАРЕЮ, а затем ПКМ на БУР, чтобы соединить их проводом.",
                "- Бур не будет приносить доход без электричества (красный индикатор).",
                "",
                "3. ОБОРОНА И ЛЮДИ:",
                "- Каждую МИНУТУ на базу нападают люди. С каждой волной их становится больше.",
                "- Пришельцы автоматически атакуют ближайших людей.",
                "- Если людей больше, чем пришельцев, они начнут КРУШИТЬ ваши постройки.",
                "",
                "4. УСЛОВИЕ ПОРАЖЕНИЯ:",
                "- Если все ваши постройки будут уничтожены — миссия провалена.",
                "",
                "Нажмите любую клавишу, чтобы вернуться в меню."
            ]
            for i, line in enumerate(rules):
                window.blit(small_font.render(line, True, WHITE), (180, 80 + i * 30))

    elif game_over:
        window.fill(BLACK)
        window.blit(large_font.render("КОЛОНИЯ УНИЧТОЖЕНА", True, RED), (WIDTH // 2 - 350, HEIGHT // 2 - 50))
        window.blit(font.render("Нажми R, чтобы вернуться в главное меню", True, WHITE),
                    (WIDTH // 2 - 280, HEIGHT // 2 + 50))

    else:
        window.blit(game_bg, (0, 0))
        all_builds = houses + drills + batteries
        if started and len(all_builds) == 0:
            game_over = True

        if time.time() - last_income >= 1:
            for d in drills:
                if d.ready and d.powered: money += 10
            last_income = time.time()

        if time.time() - last_human_spawn >= 60:
            for _ in range(human_wave_size):
                humans.append(Human(random.randint(1100, 1150), random.randint(100, 700)))
            human_wave_size += difficulty_step
            last_human_spawn = time.time()

        pygame.draw.rect(window, GRAY, (0, 0, 120, HEIGHT))
        window.blit(house_img, (20, 100))
        window.blit(drill_img, (20, 220))
        window.blit(battery_img, (20, 340))

        window.blit(font.render(f"$ {money}", True, WHITE), (950, 20))
        window.blit(font.render(f"Aliens: {len(aliens)}", True, GREEN), (950, 60))
        window.blit(font.render(f"Humans: {len(humans)}", True, RED), (950, 100))
        window.blit(small_font.render(f"Next wave: {human_wave_size}", True, YELLOW), (950, 140))

        for wire in wires:
            if wire[0] in batteries and wire[1] in drills:
                pygame.draw.line(window, YELLOW, wire[0].rect.center, wire[1].rect.center, 5)

        for b in all_builds: b.draw()
        for a in aliens: a.move(humans); a.draw()
        for h in humans[:]:
            h.move(all_builds, aliens);
            h.draw()
            if h.hp <= 0: humans.remove(h)

    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False

        if event.type == pygame.KEYDOWN:
            if how_to_mode: how_to_mode = False
            if game_over and event.key == pygame.K_r:
                reset_game()
                menu = True

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if menu and not how_to_mode:
                if btn_easy.collidepoint(event.pos):
                    human_wave_size, difficulty_step, menu = 5, 5, False
                elif btn_hard.collidepoint(event.pos):
                    human_wave_size, difficulty_step, menu = 10, 10, False
                elif btn_insane.collidepoint(event.pos):
                    human_wave_size, difficulty_step, menu = 15, 15, False
                elif how_to_button.collidepoint(event.pos):
                    how_to_mode = True
                elif exit_button.collidepoint(event.pos):
                    running = False
                last_human_spawn = time.time()

            elif not menu and not game_over:
                if event.button == 1:
                    if house_button.collidepoint(event.pos):
                        selected_build = "house"
                    elif drill_button.collidepoint(event.pos):
                        selected_build = "drill"
                    elif battery_button.collidepoint(event.pos):
                        selected_build = "battery"
                    elif mx > 150:
                        if selected_build == "house" and money >= 200:
                            houses.append(Building(mx, my, house_img, 200, "house"))
                            money -= 200
                            started = True
                            for _ in range(2): aliens.append(Alien(mx, my))
                        elif selected_build == "battery" and money >= 100:
                            batteries.append(Building(mx, my, battery_img, 100, "battery"))
                            money -= 100
                            started = True
                        elif selected_build == "drill" and money >= 300 and len(aliens) >= 2:
                            drills.append(Building(mx, my, drill_img, 300, "drill"))
                            money -= 300
                            started = True
                            for _ in range(2):
                                if aliens: aliens.pop()
                if event.button == 3:
                    for b in batteries:
                        if b.rect.collidepoint(event.pos): selected_battery = b
                    for d in drills:
                        if d.rect.collidepoint(event.pos) and selected_battery:
                            d.powered = True
                            wires.append((selected_battery, d))
                            selected_battery = None

    pygame.display.update()
    clock.tick(60)

pygame.quit()