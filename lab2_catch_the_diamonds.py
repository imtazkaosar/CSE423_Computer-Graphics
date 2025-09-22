from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import sys
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18, GLUT_BITMAP_TIMES_ROMAN_24


# Global variables
window_width, window_height = 800, 600
catcher_width, catcher_height = 50, 10
catcher_x = window_width // 2 - catcher_width // 2
catcher_y = 50
diamond_size = 20
diamond_x = random.randint(0, window_width - diamond_size)
diamond_y = window_height
score = 0
game_over = False
paused = False
last_time = time.time()
fall_speed = 100  # pixels per second
catcher_color = (1, 1, 1)

# Midpoint Line Drawing Utilities ------------------------------
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)  # White text
    glRasterPos2i(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1

    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0: return 0
        elif dx <= 0 and dy >= 0: return 3
        elif dx <= 0 and dy <= 0: return 4
        elif dx >= 0 and dy <= 0: return 7
    else:
        if dx >= 0 and dy >= 0: return 1
        elif dx <= 0 and dy >= 0: return 2
        elif dx <= 0 and dy <= 0: return 5
        elif dx >= 0 and dy <= 0: return 6

def convert_to_zone0(x, y, zone):
    if zone == 0: return x, y
    elif zone == 1: return y, x
    elif zone == 2: return y, -x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return -y, x
    elif zone == 7: return x, -y

def convert_back_from_zone0(x, y, zone):
    if zone == 0: return x, y
    elif zone == 1: return y, x
    elif zone == 2: return -y, x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return y, -x
    elif zone == 7: return x, -y

def draw_pixel(x, y):
    glBegin(GL_POINTS)
    glVertex2i(int(x), int(y))
    glEnd()

def draw_line(x1, y1, x2, y2):
    zone = find_zone(x1, y1, x2, y2)
    x1_, y1_ = convert_to_zone0(x1, y1, zone)
    x2_, y2_ = convert_to_zone0(x2, y2, zone)

    dx = x2_ - x1_
    dy = y2_ - y1_
    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    x = x1_
    y = y1_

    while x <= x2_:
        x_draw, y_draw = convert_back_from_zone0(x, y, zone)
        draw_pixel(x_draw, y_draw)
        if d > 0:
            d += incNE
            y += 1
        else:
            d += incE
        x += 1

# --------------------------------------------------------------

# Draw shapes using midpoint line algorithm --------------------

def draw_diamond(x, y, size):
    half = size // 2
    draw_line(x, y + half, x + half, y)
    draw_line(x + half, y, x, y - half)
    draw_line(x, y - half, x - half, y)
    draw_line(x - half, y, x, y + half)

def draw_catcher(x, y, width, height):
    draw_line(x, y, x + width, y)
    draw_line(x, y, x, y + height)
    draw_line(x + width, y, x + width, y + height)
    draw_line(x, y + height, x + width, y + height)


# --------------------------------------------------------------

# collision detection
def has_collided(ax, ay, aw, ah, bx, by, bw, bh):
    return (ax < bx + bw and ax + aw > bx and
            ay < by + bh and ay + ah > by)

# Game logic
def reset_game():
    global diamond_x, diamond_y, score, game_over, catcher_color, fall_speed
    diamond_x = random.randint(0, window_width - diamond_size)
    diamond_y = window_height
    score = 0
    fall_speed = 100
    game_over = False
    catcher_color = (1, 1, 1)
    print("Starting Over")

def toggle_pause():
    global paused
    paused = not paused

def exit_game():
    print(f"Goodbye. Final Score: {score}")
    glutLeaveMainLoop()

# Input
def special_keys(key, x, y):
    global catcher_x
    if game_over or paused:
        return

    if key == GLUT_KEY_LEFT and catcher_x > 0:
        catcher_x -= 20
    elif key == GLUT_KEY_RIGHT and catcher_x < window_width - catcher_width:
        catcher_x += 20

# Mouse (Buttons)
def mouse(button, state, x, y):
    print(f"Mouse clicked at: ({x}, {y})") ##mouse working or not
    global window_height
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        y = window_height - y  # Flip y-coordinate

        # Restart button
        if 20 < x < 70 and window_height - 40 < y < window_height - 10:
            reset_game()

        # Pause/Play button
        elif 100 < x < 150 and window_height - 40 < y < window_height - 10:
            toggle_pause()

        # Exit button
        elif 180 < x < 230 and window_height - 40 < y < window_height - 10:
            exit_game()



# Draw UI Buttons
def draw_buttons():
    # Restart (teal)
    glColor3f(0, 1, 1)
    draw_line(40, window_height - 25, 60, window_height - 15)
    draw_line(40, window_height - 25, 60, window_height - 35)
    draw_line(60, window_height - 15, 60, window_height - 35)

    # Play/Pause (amber)
    glColor3f(1, 0.5, 0)
    if paused:
        draw_line(110, window_height - 35, 110, window_height - 15)
        draw_line(120, window_height - 35, 120, window_height - 15)
    else:
        draw_line(110, window_height - 35, 130, window_height - 25)
        draw_line(130, window_height - 25, 110, window_height - 15)
        draw_line(110, window_height - 15, 110, window_height - 35)

    # Exit (red)
    glColor3f(1, 0, 0)
    draw_line(190, window_height - 35, 210, window_height - 15)
    draw_line(190, window_height - 15, 210, window_height - 35)

# Display
def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    global diamond_x, diamond_y, last_time, fall_speed, score, game_over, catcher_color

    current_time = time.time()
    dt = current_time - last_time
    last_time = current_time

    if not game_over and not paused:
        diamond_y -= fall_speed * dt
        fall_speed += 2 * dt  # Increase speed over time

    # Collision
    if has_collided(catcher_x, catcher_y, catcher_width, catcher_height,
                    diamond_x, diamond_y, diamond_size, diamond_size):
        score += 1
        print(f"Score: {score}")
        diamond_x = random.randint(0, window_width - diamond_size)
        diamond_y = window_height
        fall_speed += 10

    if diamond_y < 0 and not game_over:
        game_over = True
        catcher_color = (1, 0, 0)
        print(f"Game Over. Final Score: {score}")

    # Draw diamond
    glColor3f(random.random(), random.random(), random.random())
    draw_diamond(diamond_x + diamond_size // 2, int(diamond_y), diamond_size)

    # Draw catcher
    glColor3f(*catcher_color)
    draw_catcher(catcher_x, catcher_y, catcher_width, catcher_height)

    # Draw buttons
    draw_buttons()
    draw_text(20, window_height - 60, f"Score: {score}")

    glutSwapBuffers()


# Setup
def init():
    glClearColor(0.1, 0.1, 0.1, 1)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)
    glPointSize(2)
    glMatrixMode(GL_MODELVIEW)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(window_width, window_height)
    glutCreateWindow(b"Catch the Diamonds! - Midpoint Line Drawing")
    init()
    glutDisplayFunc(display)
    glutSpecialFunc(special_keys)
    glutMouseFunc(mouse)
    glutIdleFunc(display)
    glutMainLoop()

if __name__ == "__main__":
    main()
