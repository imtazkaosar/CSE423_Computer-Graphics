from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
width, height = 800, 600
raindrops = []
rain_direction = 0.0
num_drops = 300
sky_day = [0.5, 0.8, 1.0]  
sky_night = [0.1, 0.1, 0.2] 
sky_transition = 0.0         
transition_direction = 1     

def init_rain():
    global raindrops
    raindrops = []
    for _ in range(num_drops):
        x = random.uniform(-1.0, 1.0)
        y = random.uniform(-1.0, 1.0)
        raindrops.append([x, y])

def interpolate_color(c1, c2, t):
    r = c1[0] * (1 - t) + c2[0] * t
    g = c1[1] * (1 - t) + c2[1] * t
    b = c1[2] * (1 - t) + c2[2] * t
    return [r, g, b]


def draw_background():
    global sky_transition
    color = interpolate_color(sky_night, sky_day, sky_transition)

    # Sky
    glColor3f(*color)
    glBegin(GL_TRIANGLES)
    glVertex2f(-1, 0)
    glVertex2f(1, 0)
    glVertex2f(-1, 1)
    glVertex2f(1, 0)
    glVertex2f(1, 1)
    glVertex2f(-1, 1)
    glEnd()

    # Ground
    glColor3f(0.6, 0.5, 0.4)
    glBegin(GL_TRIANGLES)
    glVertex2f(-1, -1)
    glVertex2f(1, -1)
    glVertex2f(-1, 0)
    glVertex2f(1, -1)
    glVertex2f(1, 0)
    glVertex2f(-1, 0)
    glEnd()

def draw_house():
    # Roof
    glColor3f(0.6, 0.2, 0.2)
    glBegin(GL_TRIANGLES)
    glVertex2f(-0.4, -0.2)
    glVertex2f(0.0, 0.2)
    glVertex2f(0.4, -0.2)
    glEnd()

    # Body
    glColor3f(0.9, 0.6, 0.4)
    glBegin(GL_TRIANGLES)
    glVertex2f(-0.3, -0.6)
    glVertex2f(-0.3, -0.2)
    glVertex2f(0.3, -0.2)
    glVertex2f(0.3, -0.2)
    glVertex2f(0.3, -0.6)
    glVertex2f(-0.3, -0.6)
    glEnd()

    # Door
    glColor3f(0.3, 0.2, 0.1)
    glBegin(GL_LINES)
    glVertex2f(-0.05, -0.6)
    glVertex2f(-0.05, -0.4)
    glVertex2f(0.05, -0.6)
    glVertex2f(0.05, -0.4)
    glVertex2f(-0.05, -0.4)
    glVertex2f(0.05, -0.4)
    glEnd()

        # Left window
    glColor3f(0.2, 0.4, 0.8)
    glBegin(GL_LINES)
    glVertex2f(-0.25, -0.3)
    glVertex2f(-0.15, -0.3)
    glVertex2f(-0.25, -0.4)
    glVertex2f(-0.15, -0.4)
    glVertex2f(-0.25, -0.3)
    glVertex2f(-0.25, -0.4)
    glVertex2f(-0.15, -0.3)
    glVertex2f(-0.15, -0.4)
    glEnd()

    # Right window
    glColor3f(0.2, 0.4, 0.8)
    glBegin(GL_LINES)
    glVertex2f(0.15, -0.3)
    glVertex2f(0.25, -0.3)
    glVertex2f(0.15, -0.4)
    glVertex2f(0.25, -0.4)
    glVertex2f(0.15, -0.3)
    glVertex2f(0.15, -0.4)
    glVertex2f(0.25, -0.3)
    glVertex2f(0.25, -0.4)
    glEnd()

def draw_rain():
    glColor3f(0.0, 0.0, 0.0)
    glBegin(GL_LINES)
    for drop in raindrops:
        x, y = drop
        glVertex2f(x, y)
        glVertex2f(x + 0.01 * rain_direction, y - 0.05)
    glEnd()

def update():
    global sky_transition, transition_direction

    # Update raindrop positions
    for i in range(len(raindrops)):
        raindrops[i][1] -= 0.02
        raindrops[i][0] += 0.002 * rain_direction

        # Wrap horizontally
        if raindrops[i][0] > 1.0:
            raindrops[i][0] -= 2.0
        elif raindrops[i][0] < -1.0:
            raindrops[i][0] += 2.0

        # Reset raindrop if it goes below
        if raindrops[i][1] < -1.0:
            raindrops[i][1] = 1.0
            raindrops[i][0] = random.uniform(-1.0, 1.0)

    # Update sky color transition
    step = 0.001
    sky_transition += transition_direction * step
    sky_transition = max(0.0, min(1.0, sky_transition))

    glutPostRedisplay()

def display():
    glClear(GL_COLOR_BUFFER_BIT)
    draw_background()
    draw_house()
    draw_rain()
    glFlush()

def keyboard(key, x, y):
    global transition_direction
    if key == b'd':
        transition_direction = 1  # fade to day
    elif key == b'n':
        transition_direction = -1  # fade to night

def special_keys(key, x, y):
    global rain_direction
    if key == GLUT_KEY_LEFT:
        rain_direction -= 0.1
    elif key == GLUT_KEY_RIGHT:
        rain_direction += 0.1

def reshape(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-1.0, 1.0, -1.0, 1.0)
    glMatrixMode(GL_MODELVIEW)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB)
    glutInitWindowSize(width, height)
    glutCreateWindow(b"OpenGL Rain House Scene")
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)
    glutIdleFunc(update)
    init_rain()
    glutMainLoop()

main()
