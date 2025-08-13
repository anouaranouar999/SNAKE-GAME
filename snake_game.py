from tkinter import *
import random
import time
import pygame
import threading

# تهيئة الصوت
pygame.mixer.init()

try:
    eat_sound = pygame.mixer.Sound("eat.wav")
    gameover_sound = pygame.mixer.Sound("gameover.wav")
except:
    eat_sound = None
    gameover_sound = None

# إعدادات اللعبة
GAME_WIDTH = 800
GAME_HEIGHT = 500
SPEED = 130
SPACE_SIZE = 30
BODY_PARTS = 3
SNAKE_COLOR = "green"
FOOD_COLOR = "red"
BACKGROUND_COLOR = "black"

game_running = True
direction = "down"
score = 0
start_time = time.time()

# نافذة اللعبة
window = Tk()
window.title("Snake Game")
window.resizable(False, False)

# إطار النقاط والوقت
top_frame = Frame(window, height=40)
top_frame.pack(fill=X)

label = Label(top_frame, text=f"Score: {score}", font=("consolas", 18))
label.pack(side=LEFT, padx=20)

timer_label = Label(top_frame, text="Time: 0s", font=("consolas", 18))
timer_label.pack(side=RIGHT, padx=20)

canvas = Canvas(window, bg=BACKGROUND_COLOR, width=GAME_WIDTH, height=GAME_HEIGHT)
canvas.pack()

window.update()

# تمركز النافذة
win_w = window.winfo_width()
win_h = window.winfo_height()
screen_w = window.winfo_screenwidth()
screen_h = window.winfo_screenheight()
x = int((screen_w / 2) - (win_w / 2))
y = int((screen_h / 2) - (win_h / 2))
window.geometry(f"{win_w}x{win_h}+{x}+{y}")


class Snake:
    def __init__(self):
        self.body_size = BODY_PARTS
        self.coordinates = [[0, 0] for _ in range(BODY_PARTS)]
        self.squares = []

        for x, y in self.coordinates:
            square = canvas.create_rectangle(
                x, y, x + SPACE_SIZE, y + SPACE_SIZE, fill=SNAKE_COLOR, tag="snake"
            )
            self.squares.append(square)


class Food:
    def __init__(self):
        # توزيع الطعام بطريقة أكثر توازناً
        if random.random() < 0.5:
            x = random.randint(2, (GAME_WIDTH - SPACE_SIZE) // SPACE_SIZE - 2) * SPACE_SIZE
            y = random.randint(2, (GAME_HEIGHT - SPACE_SIZE) // SPACE_SIZE - 2) * SPACE_SIZE
        else:
            x = random.randint(0, (GAME_WIDTH - SPACE_SIZE) // SPACE_SIZE) * SPACE_SIZE
            y = random.randint(0, (GAME_HEIGHT - SPACE_SIZE) // SPACE_SIZE) * SPACE_SIZE

        self.coordinates = [x, y]
        canvas.create_oval(
            x, y, x + SPACE_SIZE, y + SPACE_SIZE, fill=FOOD_COLOR, tag="food"
        )


def next_turn(snake, food):
    if not game_running:
        return

    x, y = snake.coordinates[0]

    if direction == "up":
        y -= SPACE_SIZE
    elif direction == "down":
        y += SPACE_SIZE
    elif direction == "left":
        x -= SPACE_SIZE
    elif direction == "right":
        x += SPACE_SIZE

    snake.coordinates.insert(0, [x, y])
    square = canvas.create_rectangle(
        x, y, x + SPACE_SIZE, y + SPACE_SIZE, fill=SNAKE_COLOR
    )
    snake.squares.insert(0, square)

    # تعديل المقارنة باستخدام مدى تقارب بدلاً من تطابق دقيق
    if abs(x - food.coordinates[0]) < SPACE_SIZE and abs(y - food.coordinates[1]) < SPACE_SIZE:
        if eat_sound:
            threading.Thread(target=lambda: eat_sound.play()).start()
        global score
        score += 1
        label.config(text=f"Score: {score}")
        canvas.delete("food")
        food = Food()
    else:
        del snake.coordinates[-1]
        canvas.delete(snake.squares[-1])
        del snake.squares[-1]

    if check_collisions(snake):
        game_over()
    else:
        window.after(SPEED, next_turn, snake, food)


def change_direction(new_direction):
    global direction
    if not game_running:
        return

    if new_direction == "left" and direction != "right":
        direction = new_direction
    elif new_direction == "right" and direction != "left":
        direction = new_direction
    elif new_direction == "up" and direction != "down":
        direction = new_direction
    elif new_direction == "down" and direction != "up":
        direction = new_direction


def check_collisions(snake):
    x, y = snake.coordinates[0]

    if x < 0 or x >= GAME_WIDTH or y < 0 or y >= GAME_HEIGHT:
        return True

    for body in snake.coordinates[1:]:
        if x == body[0] and y == body[1]:
            return True

    return False


def game_over():
    global game_running
    game_running = False
    canvas.delete(ALL)

    if gameover_sound:
        threading.Thread(target=lambda: gameover_sound.play()).start()

    canvas.create_text(
        GAME_WIDTH / 2,
        GAME_HEIGHT / 2 - 70,
        font=("consolas", 45),
        text="GAME OVER",
        fill="red",
    )

    retry_button = Button(window, text="play again", font=("consolas", 18), command=restart_game)
    canvas.create_window(GAME_WIDTH / 2, GAME_HEIGHT / 2 + 20, window=retry_button)


def restart_game():
    global score, direction, game_running, snake, food, start_time

    canvas.delete("all")
    score = 0
    direction = "down"
    game_running = True
    label.config(text=f"Score: {score}")
    start_time = time.time()

    snake = Snake()
    food = Food()
    update_timer()
    next_turn(snake, food)


def update_timer():
    if game_running:
        elapsed = int(time.time() - start_time)
        timer_label.config(text=f"Time: {elapsed}s")
        window.after(1000, update_timer)


# التحكم في الاتجاهات
window.bind("<Left>", lambda event: change_direction("left"))
window.bind("<Right>", lambda event: change_direction("right"))
window.bind("<Up>", lambda event: change_direction("up"))
window.bind("<Down>", lambda event: change_direction("down"))

# بدء اللعبة
snake = Snake()
food = Food()
update_timer()
next_turn(snake, food)

window.mainloop()