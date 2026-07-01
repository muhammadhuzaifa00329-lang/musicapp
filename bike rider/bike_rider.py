from ursina import *
from random import randint

app = Ursina()

window.title = "Advanced 3D Fighter Jet"

# World
Sky()

ground = Entity(
    model='plane',
    scale=(500,1,500),
    texture='white_cube',
    texture_scale=(100,100),
    collider='box'
)

# Mountains
for i in range(30):
    Entity(
        model='cube',
        color=color.gray,
        scale=(20, randint(20,60), 20),
        position=(randint(-250,250), 0, randint(50,450))
    )

# Clouds
clouds = []
for i in range(20):
    cloud = Entity(
        model='sphere',
        color=color.white,
        scale=5,
        position=(randint(-200,200), randint(30,60), randint(0,400))
    )
    clouds.append(cloud)

# Player Jet (placeholder)
player = Entity(
    model='cube',
    color=color.azure,
    scale=(1,0.3,2),
    position=(0,10,0),
    collider='box'
)

camera.parent = player
camera.position = (0,5,-15)
camera.rotation_x = 15

# UI
score = 0
level = 1
health = 100

score_text = Text(text='Score: 0', position=(-0.85,0.45))
health_text = Text(text='Health: 100', position=(-0.85,0.40))
level_text = Text(text='Level: 1', position=(-0.85,0.35))

# Weapons
bullets = []
missiles = []
bombs = []

# Enemies
enemies = []

def create_enemy():
    enemy = Entity(
        model='cube',
        color=color.red,
        scale=(1,0.3,2),
        position=(randint(-50,50),10,randint(100,250)),
        collider='box'
    )
    enemies.append(enemy)

for i in range(10):
    create_enemy()

# Boss
boss = Entity(
    model='cube',
    color=color.orange,
    scale=(8,2,8),
    position=(0,20,350),
    collider='box',
    enabled=False
)

boss_health = 500

def shoot():
    bullet = Entity(
        model='sphere',
        color=color.yellow,
        scale=0.2,
        position=player.position + Vec3(0,0,2)
    )
    bullets.append(bullet)

def launch_missile():
    missile = Entity(
        model='cube',
        color=color.red,
        scale=(0.2,0.2,1),
        position=player.position + Vec3(0,0,2)
    )
    missiles.append(missile)

def drop_bomb():
    bomb = Entity(
        model='sphere',
        color=color.black,
        scale=0.5,
        position=player.position
    )
    bombs.append(bomb)

def input(key):
    if key == 'space':
        shoot()

    if key == 'm':
        launch_missile()

    if key == 'b':
        drop_bomb()

def update():
    global score, level, health, boss_health

    speed = 20 * time.dt

    # Movement
    if held_keys['a']:
        player.x -= speed
    if held_keys['d']:
        player.x += speed
    if held_keys['w']:
        player.z += speed
    if held_keys['s']:
        player.z -= speed

    # Clouds movement
    for cloud in clouds:
        cloud.x += 2 * time.dt
        if cloud.x > 250:
            cloud.x = -250

    # Bullets
    for bullet in bullets[:]:
        bullet.z += 80 * time.dt

        for enemy in enemies[:]:
            if bullet.intersects(enemy).hit:
                score += 10
                score_text.text = f"Score: {score}"

                enemy.position = (
                    randint(-50,50),
                    10,
                    randint(150,300)
                )

                destroy(bullet)
                bullets.remove(bullet)
                break

    # Missiles
    for missile in missiles[:]:
        missile.z += 120 * time.dt

        if boss.enabled and missile.intersects(boss).hit:
            boss_health -= 25
            destroy(missile)
            missiles.remove(missile)

    # Bombs
    for bomb in bombs[:]:
        bomb.y -= 20 * time.dt

        if bomb.y <= 0:
            destroy(bomb)
            bombs.remove(bomb)

    # Enemy movement
    for enemy in enemies:
        enemy.z -= (5 + level) * time.dt

        if enemy.z < player.z:
            health -= 10
            health_text.text = f"Health: {health}"

            enemy.z = randint(150,300)
            enemy.x = randint(-50,50)

    # Levels
    if score >= 100:
        level = 2
    if score >= 250:
        level = 3
    if score >= 500:
        level = 4

    level_text.text = f"Level: {level}"

    # Boss
    if score >= 300:
        boss.enabled = True

    if boss.enabled:
        boss.x = 50 * sin(time.time())

        if boss_health <= 0:
            score += 1000
            score_text.text = f"Score: {score}"
            boss.enabled = False

    # Game Over
    if health <= 0:
        Text(
            text="GAME OVER",
            scale=4,
            origin=(0,0)
        )
        application.pause()

app.run()
player2_health = 100
for bullet in bullets[:]:

    if 'player2' in globals():

        if bullet.intersects(player2).hit:

            player2_health -= 10

            destroy(bullet)

            if bullet in bullets:
                bullets.remove(bullet)

            print("Player 2 Health:", player2_health)
            if player2_health <= 0:
                destroy(player2)

    Text(
        text="PLAYER 1 WINS!",
        scale=3,
        color=color.yellow
    )
    def restart_game():
        global health, player2_health, score, level
    
        health = 100
        player2_health = 100
        score = 0
        level = 1

        player.position = (0,10,0)