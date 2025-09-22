from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT import glutBitmapCharacter, GLUT_BITMAP_HELVETICA_18
import math
import random

# Global / Game State

# Camera-related variables
# We'll drive this from spherical params in third-person; first-person overrides.
camera_pos = (0, 500, 500)
cam_orbit_angle = 0.0          # around Z, degrees
cam_radius = 900.0
cam_height = 450.0
first_person = False           # toggled by right mouse button

fovY = 120                     # Field of view
GRID_LENGTH = 600              # Half-length of grid extents
TILE = 60                      # tile size for grid quads (multiple of spacing)
rand_var = 423                 # shown in HUD

# Player & gun
player_pos = [0.0, 0.0]        # x, y on the grid; z = 0 plane
player_height = 60.0           # approximate height for first-person offset
gun_angle = 0.0                # yaw around z-axis, degrees
move_speed = 8.0               # units per frame
turn_speed = 3.0               # degrees per frame

# Bullets
bullets = []                   # list of dicts: {x,y,z,angle,spd,alive}
bullet_speed = 30.0
bullet_size = 12.0
bullet_cooldown_frames = 7
bullet_cooldown = 0

# Enemies
NUM_ENEMIES = 5
enemies = []                   # list of dicts: {x,y,phase,base_r,alive}
enemy_speed = 0.2
enemy_base_radius = 35.0
enemy_phase_step = 0.10

# Game stats
life = 5
score = 0
missed = 0
game_over = False
lying_progress = 0.0           # for "lie down" animation 0..90 degrees

# Cheats
cheat_on = False               # 'C' toggles
cheat_follow_cam = False       # 'V' toggles (only visible in first-person + cheat)
cheat_rotate_speed = 2.0       # degrees/frame
cheat_auto_fire_frames = 0

# Misc
random.seed(42)


# Text rendering (from template)
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)  # left, right, bottom, top

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# Models
def draw_cuboid(w, d, h):
    """Centered cuboid using scaled cube, uses only glutSolidCube (allowed)."""
    glPushMatrix()
    # glutSolidCube draws a cube of given edge length centered at origin.
    # We approximate a cuboid by non-uniform scaling of a unit cube.
    # Use 1 and then scale to desired size.
    glScalef(w, d, h)
    glutSolidCube(1.0)
    glPopMatrix()


def draw_player():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 0.0)
    if game_over:
        glRotatef(90, 0, 1, 0)
    # Base (feet/platform)
    glColor3f(0.2, 0.6, 0.9)
    draw_cuboid(50, 50, 12)

    # Torso (cuboid)
    glTranslatef(0, 0, 40)
    glColor3f(0.3, 0.9, 0.7)
    draw_cuboid(40, 30, 60)

    # Neck (small cylinder)
    glTranslatef(0, 0, 40)
    glColor3f(0.9, 0.8, 0.4)
    glPushMatrix()
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 6, 6, 12, 10, 1)
    glPopMatrix()

    # Head (sphere)
    glTranslatef(0, 0, 16)
    glColor3f(0, 0, 0)
    gluSphere(gluNewQuadric(), 18, 14, 14)

    # Gun mount at chest height: rotate with gun_angle
    glTranslatef(0, 0, -36)  # go back to chest level
    glRotatef(gun_angle, 0, 0, 1)

    # Gun body (cylinder)
    glColor3f(0.8, 0.2, 0.2)
    glPushMatrix()
    glTranslatef(25, 0, 10)
    glRotatef(90, 0, 1, 0)   # point along +X
    gluCylinder(gluNewQuadric(), 6, 6, 50, 12, 1)
    glPopMatrix()

    # Gun barrel (longer, thinner cylinder)
    glColor3f(0.9, 0.9, 0.1)
    glPushMatrix()
    glTranslatef(50, 0, 10)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 3, 3, 60, 10, 1)
    glPopMatrix()

    # Shoulder pads (cuboids)
    glColor3f(0.2, 0.2, 0.8)
    glPushMatrix()
    glTranslatef(0, 15, 18)
    draw_cuboid(24, 10, 12)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -15, 18)
    draw_cuboid(24, 10, 12)
    glPopMatrix()

    glPopMatrix()


def draw_enemy(e):
    """Enemy is 2 spheres that pulsate."""
    x, y = e["x"], e["y"]
    phase = e["phase"]
    base = e["base_r"]
    r1 = base + 6.0 * math.sin(phase)
    r2 = base * 0.75 + 5.0 * math.sin(phase + 1.0)

    glPushMatrix()
    glTranslatef(x, y, 0)

    # Lower sphere
    glColor3f(1, 0.3, 0.3)
    gluSphere(gluNewQuadric(), max(8.0, r1), 14, 14)

    # Upper sphere
    glTranslatef(0, 0, r1 + r2)
    glColor3f(0, 0, 0)
    gluSphere(gluNewQuadric(), max(6.0, r2), 14, 14)

    glPopMatrix()


def draw_bullet(b):
    glPushMatrix()
    glTranslatef(b["x"], b["y"], b["z"])
    glColor3f(1.0, 1.0, 0.2)
    # Oriented visually: just a cube (no extra rotation needed)
    glutSolidCube(bullet_size)
    glPopMatrix()


# World (Grid + Walls)
def draw_grid_and_walls():
    # Draw chess board pattern floor
    grid_size = 50

    # Draw chess board squares
    glBegin(GL_QUADS)

    for i in range(-GRID_LENGTH, GRID_LENGTH, grid_size):
        for j in range(-GRID_LENGTH, GRID_LENGTH, grid_size):
            # Determine if square should be purple or white
            # Create checkerboard pattern
            square_i = (i + GRID_LENGTH) // grid_size
            square_j = (j + GRID_LENGTH) // grid_size

            if (square_i + square_j) % 2 == 0:
                glColor3f(1, 1, 1)  # White
            else:
                glColor3f(0.8, 0.6, 0.8)  # Light purple

            # Draw the square
            glVertex3f(i, j, 0)
            glVertex3f(i + grid_size, j, 0)
            glVertex3f(i + grid_size, j + grid_size, 0)
            glVertex3f(i, j + grid_size, 0)

    glEnd()

    # Four vertical boundary walls using quads (height H)
    H = 120.0
    glColor3f(0.3, 0.3, 0.4)

    # Draw four thick colored walls as arena boundaries
    # WALL_THICKNESS = 20.0
    wall_height = 100

    glBegin(GL_QUADS)

    # Top wall (Blue)
    glColor3f(0, 0, 1)  # Blue
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, wall_height)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, wall_height)

    # Bottom wall (Green)
    glColor3f(0, 1, 0)  # Green
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, wall_height)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, wall_height)

    # Right wall (Cyan)
    glColor3f(0, 1, 1)  # Cyan
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, wall_height)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, wall_height)

    # Left wall (White)
    glColor3f(1, 1, 1)  # White
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, wall_height)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, wall_height)

    glEnd()

    


# Spawning & helpers
def clamp_to_arena(x, y, pad=20):
    m = GRID_LENGTH - pad
    return max(-m, min(m, x)), max(-m, min(m, y))

def random_spawn_point():
    # spawn at random edge (outside-in)
    side = random.randint(0, 3)
    offset = random.uniform(-GRID_LENGTH + 40, GRID_LENGTH - 40)
    if side == 0:   # +X edge
        return GRID_LENGTH - 40, offset
    if side == 1:   # -X edge
        return -GRID_LENGTH + 40, offset
    if side == 2:   # +Y edge
        return offset, GRID_LENGTH - 40
    return offset, -GRID_LENGTH + 40

def init_enemies():
    enemies.clear()
    for _ in range(NUM_ENEMIES):
        x, y = random_spawn_point()
        enemies.append({
            "x": x, "y": y,
            "phase": random.uniform(0, math.pi*2),
            "base_r": enemy_base_radius,
            "alive": True
        })

def reset_game():
    global player_pos, gun_angle, bullets, life, score, missed, game_over, lying_progress
    global cheat_on, cheat_follow_cam, first_person, bullet_cooldown, cam_orbit_angle, cam_height
    player_pos = [0.0, 0.0]
    gun_angle = 0.0
    bullets = []
    life = 5
    score = 0
    missed = 0
    game_over = False
    lying_progress = 0.0
    cheat_on = False
    cheat_follow_cam = False
    first_person = False
    bullet_cooldown = 0
    cam_orbit_angle = 0.0
    cam_height = 450.0
    init_enemies()


# Input
def keyboardListener(key, x, y):
    """
    Handles keyboard inputs for player movement, gun rotation, camera updates, and cheat mode toggles.
    """
    global player_pos, gun_angle, cheat_on, cheat_follow_cam, game_over

    if game_over:
        if key == b'r':
            reset_game()
        return

    # Move forward (W key)
    if key == b'w':
        rad = math.radians(gun_angle)
        dx = math.cos(rad) * move_speed
        dy = math.sin(rad) * move_speed
        nx, ny = player_pos[0] + dx, player_pos[1] + dy
        player_pos[0], player_pos[1] = clamp_to_arena(nx, ny, pad=40)

    # Move backward (S key)
    if key == b's':
        rad = math.radians(gun_angle)
        dx = -math.cos(rad) * move_speed
        dy = -math.sin(rad) * move_speed
        nx, ny = player_pos[0] + dx, player_pos[1] + dy
        player_pos[0], player_pos[1] = clamp_to_arena(nx, ny, pad=40)

    # Rotate gun left (A key)
    if key == b'a':
        gun_rotate(-turn_speed)

    # Rotate gun right (D key)
    if key == b'd':
        gun_rotate(turn_speed)

    # Toggle cheat mode (C key)
    if key == b'c':
        cheat_on = not cheat_on

    # Toggle cheat vision (V key): only meaningful in first-person + cheat
    if key == b'v':
        cheat_follow_cam = not cheat_follow_cam

    # Reset the game if R key is pressed
    if key == b'r':
        reset_game()


def gun_rotate(delta):
    global gun_angle
    gun_angle = (gun_angle + delta) % 360.0


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for adjusting the camera angle and height.
    """
    global cam_orbit_angle, cam_height

    # Move camera up (UP arrow key)
    if key == GLUT_KEY_UP:
        cam_height += 10.0

    # Move camera down (DOWN arrow key)
    if key == GLUT_KEY_DOWN:
        cam_height -= 10.0
        if cam_height < 40.0:
            cam_height = 40.0

    # moving camera left (LEFT arrow key)
    if key == GLUT_KEY_LEFT:
        cam_orbit_angle -= 2.0  # Small angle decrement for smooth movement

    # moving camera right (RIGHT arrow key)
    if key == GLUT_KEY_RIGHT:
        cam_orbit_angle += 2.0  # Small angle increment for smooth movement


def mouseListener(button, state, x, y):
    """
    Handles mouse inputs for firing bullets (left click) and toggling camera mode (right click).
    """
    global first_person
    # Left mouse button fires a bullet
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and (not game_over):
        fire_bullet()

    # Right mouse button toggles camera tracking mode
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person = not first_person


# Camera
def setupCamera():
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    global camera_pos
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)  # aspect = 1000/800 = 1.25
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        # Camera follows player at head height and looks along gun
        head_z = player_height + 30.0
        rad = math.radians(gun_angle)
        look_x = player_pos[0] + math.cos(rad) * 100.0
        look_y = player_pos[1] + math.sin(rad) * 100.0
        gluLookAt(player_pos[0], player_pos[1], head_z,
                  look_x, look_y, head_z,
                  0, 0, 1)
    else:
        # Third-person orbit around arena center (or slight bias to player if cheat-follow asked)
        cx, cy = 0.0, 0.0
        if cheat_on and cheat_follow_cam:
            cx, cy = player_pos[0], player_pos[1]
        rad = math.radians(cam_orbit_angle)
        x = cx + math.cos(rad) * cam_radius
        y = cy + math.sin(rad) * cam_radius
        z = cam_height
        camera_pos = (x, y, z)
        gluLookAt(x, y, z,
                  cx, cy, 0,
                  0, 0, 1)


# Game Logic
def fire_bullet():
    global bullets, bullet_cooldown
    if bullet_cooldown > 0:
        return
    # Spawn at gun muzzle relative to player, slightly above ground
    rad = math.radians(gun_angle)
    start_x = player_pos[0] + math.cos(rad) * 80.0
    start_y = player_pos[1] + math.sin(rad) * 80.0
    bullets.append({
        "x": start_x,
        "y": start_y,
        "z": 20.0,
        "angle": gun_angle,
        "spd": bullet_speed,
        "alive": True
    })
    bullet_cooldown = bullet_cooldown_frames


def update_bullets():
    global bullets, missed
    alive_bullets = []
    for b in bullets:
        if not b["alive"]:
            continue
        rad = math.radians(b["angle"])
        b["x"] += math.cos(rad) * b["spd"]
        b["y"] += math.sin(rad) * b["spd"]

        # If out of arena, count as missed and discard
        if abs(b["x"]) > GRID_LENGTH or abs(b["y"]) > GRID_LENGTH:
            missed += 1
            continue

        alive_bullets.append(b)

    bullets[:] = alive_bullets


def update_enemies():
    for e in enemies:
        if not e["alive"]:
            continue
        # Move toward player
        dx = player_pos[0] - e["x"]
        dy = player_pos[1] - e["y"]
        dist = math.hypot(dx, dy) + 1e-6
        step = enemy_speed
        e["x"] += (dx/dist) * step
        e["y"] += (dy/dist) * step

        # Animate pulse
        e["phase"] += enemy_phase_step


def line_of_sight_to_any_enemy(angle_deg, max_dist=1000.0, epsilon_deg=5.0):
    """Very simple LoS: enemy near the ray cast from player at angle."""
    ax = math.cos(math.radians(angle_deg))
    ay = math.sin(math.radians(angle_deg))
    px, py = player_pos
    best = None
    bestd = 1e9
    for e in enemies:
        dx = e["x"] - px
        dy = e["y"] - py
        d = math.hypot(dx, dy)
        if d > max_dist:
            continue
        # Check front-facing (dot with forward dir > 0)
        dot = dx*ax + dy*ay
        if dot <= 0:
            continue
        # Angle between forward and target
        cross = ax*dy - ay*dx
        ang_err = abs(math.degrees(math.atan2(cross, dot)))
        if ang_err <= epsilon_deg:
            if d < bestd:
                bestd = d
                best = e
    return best is not None


def handle_collisions():
    global score, life
    # Bullet vs enemy
    for b in bullets:
        if not b["alive"]:
            continue
        for e in enemies:
            if not e["alive"]:
                continue
            # Consider lower sphere as main hit volume
            dx = b["x"] - e["x"]
            dy = b["y"] - e["y"]
            dist = math.hypot(dx, dy)
            # Dynamic radius similar to enemy lower sphere
            r = e["base_r"] + 6.0 * math.sin(e["phase"])
            if dist <= r + bullet_size*0.7:
                # hit
                b["alive"] = False
                score += 1
                # respawn enemy
                nx, ny = random_spawn_point()
                e["x"], e["y"] = nx, ny
                e["phase"] = random.uniform(0, math.pi*2)

    # Enemy vs player
    for e in enemies:
        dx = e["x"] - player_pos[0]
        dy = e["y"] - player_pos[1]
        dist = math.hypot(dx, dy)
        if dist <= 40.0 + e["base_r"]*0.6:
            # touch -> lose life and push enemy back to edge
            life -= 1
            nx, ny = random_spawn_point()
            e["x"], e["y"] = nx, ny
            e["phase"] = random.uniform(0, math.pi*2)


def update_cheat_logic():
    global cheat_auto_fire_frames
    if not cheat_on:
        return
    # Rotate continuously
    gun_rotate(cheat_rotate_speed)

    # Auto-fire if an enemy is in LoS
    if cheat_auto_fire_frames > 0:
        cheat_auto_fire_frames -= 1
    else:
        if line_of_sight_to_any_enemy(gun_angle, epsilon_deg=7.5):
            fire_bullet()
            cheat_auto_fire_frames = 5


def update_game_over():
    global game_over, lying_progress
    if life <= 0 or missed >= 10:
        if not game_over:
            print("Game Over triggered")
            game_over = True
        if lying_progress < 90.0:
            lying_progress += 2.0
            print(f"Lying progress: {lying_progress}")



# Idle (game loop)
def idle():
    """
    Idle function that runs continuously:
    - Triggers screen redraw for real-time updates.
    """
    global bullet_cooldown

    if not game_over:
        # cooldown
        if bullet_cooldown > 0:
            bullet_cooldown -= 1

        update_cheat_logic()
        update_bullets()
        update_enemies()
        handle_collisions()
        update_game_over()

    glutPostRedisplay()


# Drawing
def draw_hud():
    draw_text(10, 770, f"Bullet Frenzy  |  Life: {life}   Score: {score}   Missed: {missed}")
    mode = "FIRST-PERSON" if first_person else "THIRD-PERSON"
    cheat = "ON" if cheat_on else "OFF"
    cfollow = "FOLLOW" if cheat_follow_cam else "STATIC"
    draw_text(10, 740, f"Camera: {mode}   Cheat: {cheat}   Cheat-View: {cfollow}   rand_var: {rand_var}")

    if game_over:
        draw_text(400, 420, "GAME OVER", GLUT_BITMAP_HELVETICA_18)
        draw_text(350, 390, "Press 'R' to Restart", GLUT_BITMAP_HELVETICA_18)


def draw_scene_objects():
    # Enemies
    for e in enemies:
        draw_enemy(e)

    # Bullets
    for b in bullets:
        if b["alive"]:
            draw_bullet(b)

    # Player last so it draws on top if depth not enabled
    draw_player()


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything on the screen
    """
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    setupCamera()

    # A single visible reference point (kept from template)
    glPointSize(8)
    glBegin(GL_POINTS)
    glColor3f(1, 1, 1)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glEnd()

    draw_grid_and_walls()
    draw_scene_objects()
    draw_hud()

    glutSwapBuffers()


# Main
def main():
    reset_game()

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GL_RGB | GL_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"3D OpenGL Intro - Bullet Frenzy")

    glEnable(GL_DEPTH_TEST)      
    glDisable(GL_CULL_FACE)  

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()
