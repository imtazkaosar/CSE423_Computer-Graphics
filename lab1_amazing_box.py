from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

# Point structure
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.dx = random.choice([-1, 1]) * 0.01
        self.dy = random.choice([-1, 1]) * 0.01
        self.color = [random.random(), random.random(), random.random()]

    def update(self):
        if frozen:
            return
        self.x += self.dx * speed
        self.y += self.dy * speed

        if self.x <= -1 or self.x >= 1:
            self.dx *= -1
        if self.y <= -1 or self.y >= 1:
            self.dy *= -1

# Globals
points = []
speed = 1.0
frozen = False
blinking = False
blink_state = True
last_blink_time = time.time()
width, height = 800, 600

def display():
    global blink_state, last_blink_time

    glClear(GL_COLOR_BUFFER_BIT)

    # Blink logic
    current_time = time.time()
    if blinking and not frozen and current_time - last_blink_time > 0.5:
        blink_state = not blink_state
        last_blink_time = current_time

    glBegin(GL_POINTS)
    for p in points:
        if blinking and not blink_state:
            glColor3f(0.0, 0.0, 0.0)
        else:
            glColor3f(*p.color)
        glVertex2f(p.x, p.y)
    glEnd()

    glutSwapBuffers()

def update(value):
    for p in points:
        p.update()

    glutPostRedisplay()
    glutTimerFunc(16, update, 0)  # roughly 60 FPS

def reshape(w, h):
    global width, height
    width, height = w, h
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-1.0, 1.0, -1.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def mouse(button, state, x, y):
    global blinking
    if state != GLUT_DOWN or frozen:
        return

    norm_x = (x / width) * 2 - 1
    norm_y = -((y / height) * 2 - 1)

    if button == GLUT_RIGHT_BUTTON:
        print("Right click at", norm_x, norm_y)
        points.append(Point(norm_x, norm_y))
    elif button == GLUT_LEFT_BUTTON:
        blinking = not blinking
        print("Blinking:", blinking)

def keyboard(key, x, y):
    global frozen
    if key == b' ':
        frozen = not frozen
        print("Frozen:", frozen)

def special_keys(key, x, y):
    global speed
    if frozen:
        return
    if key == GLUT_KEY_UP:
        speed += 0.5
        print("Speed increased:", speed)
    elif key == GLUT_KEY_DOWN:
        speed = max(0.5, speed - 0.5)
        print("Speed decreased:", speed)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(width, height)
    glutCreateWindow(b"Amazing Box - Python OpenGL")

    glClearColor(0.0, 0.0, 0.0, 1.0)
    glPointSize(5.0)

    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutMouseFunc(mouse)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)
    glutTimerFunc(0, update, 0)

    glutMainLoop()

if __name__ == "__main__":
    main()
