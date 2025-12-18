import pygame, math, random, settings, assets
from os import path


class Animation(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()

        # Image and positioning
        self.image = assets.TITLE_ANIMATION[0]
        self.counter = 0
        self.rect = self.image.get_rect()
        self.rect.center = pygame.Vector2(x, y)

    def update(self):
        # Animation loop
        self.counter += 1
        if self.counter >= 180:
            self.counter = 0
        temp = self.rect.center
        self.image = assets.TITLE_ANIMATION[self.counter]
        self.rect = self.image.get_rect()
        self.rect.center = temp


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()

        # Image and positioning
        self.image = pygame.Surface((10, 10))
        self.image.fill(settings.BLACK)
        self.image.set_colorkey(settings.BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = pygame.Vector2(x, y)

    def update(self) -> None:
        # Trigger powerup pick
        self.rect.y += 2
        if self.rect.colliderect(paddle):
            self.on_caught()
            powerups.remove(self)
            self.kill()

        # Powerup missed
        if self.rect.y > settings.HEIGHT - 50:
            sprites.add(
                Explosion(
                    "BLOCK_EXPLOSION_IMAGES", self.rect.centerx, self.rect.centery
                )
            )
            powerups.remove(self)
            self.kill()

    def on_caught(self) -> None:
        pass


class WidthIncreasePowerUp(PowerUp):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y)
        self.image.fill(settings.BLUE)

    def on_caught(self) -> None:
        global brick_score, score
        if paddle.width < settings.WIDTH:
            paddle.width += 20
            brick_score = max(1, brick_score - 1)
            score += 1  # 蓝道具增加1分


class WidthDecreasePowerUp(PowerUp):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y)
        self.image.fill(settings.RED)

    def on_caught(self) -> None:
        global brick_score, score
        if paddle.width > 40:
            paddle.width -= 20
            brick_score += 1
            score -= 1  # 红道具减少1分


class Explosion(pygame.sprite.Sprite):
    def __init__(self, image_sequence: str, x: int, y: int) -> None:
        super().__init__()

        # Counter for animation frames
        self.counter = 0

        # Image and positioning
        self.image_sequence = image_sequence
        self.UB = len(self.image_sequence)
        self.image = assets.get_globals()[self.image_sequence][0]
        self.image.set_colorkey(settings.BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = pygame.Vector2(x, y)

    def update(self) -> None:
        if self.counter < self.UB:
            # Update the frame
            self.image = assets.get_globals()[self.image_sequence][self.counter]

            # Increment the image counter
            self.counter += 1

            # Positioning
            temp = self.rect.center
            self.rect = self.image.get_rect()
            self.rect.center = temp

        else:
            # End the animation
            self.kill()


class FireExplosion(Explosion):
    def __init__(self, x: int, y: int):
        super().__init__("FIRE_EXPLOSION_IMAGES", x, y)

    def update(self):
        super().update()
        for block in pygame.sprite.spritecollide(self, blocks, dokill=False):
            block.destroy()


class Ball(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()

        # Image and positioning
        self.image = assets.BALL_IMAGE
        self.image.set_colorkey(settings.BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = x, y

        # Initially ball is not moving
        self.moving = False
        self.offset = x - paddle.rect.centerx

        # 2-D Vector for velocity
        self.velocity = pygame.Vector2(0, -settings.BALL_SPEED)

        # fire powerup
        self.fire = 0

    def update(self) -> None:
        if self.moving == False:
            self.rect.center = pygame.Vector2(
                paddle.rect.centerx + self.offset, paddle.rect.y - 9
            )
        else:
            self.rect = self.rect.move(self.velocity)

            # Collision with Paddle
            if pygame.sprite.collide_rect(self, paddle):
                # Ensure ball bounces off paddle
                if self.velocity.y > 0:  # Only bounce if ball is moving downward
                    offset = self.rect.centerx - paddle.rect.centerx
                    self.velocity.x = settings.BALL_SPEED * math.sin(
                        2 * offset / paddle.width
                    )
                    self.velocity.y = -math.sqrt(
                        abs(settings.BALL_SPEED**2 - self.velocity.x**2)
                    )

            # Collision with Target
            block = pygame.sprite.spritecollideany(self, blocks)
            if block:
                if self.fire > 0:
                    sprites.add(FireExplosion(self.rect.centerx, self.rect.centery))
                else:
                    block.destroy()

                if self.isCollidingHorizontally(block):
                    self.velocity.x *= -1
                else:
                    self.velocity.y *= -1

            # Collision with Walls
            wall = pygame.sprite.spritecollideany(self, walls)
            if wall:
                if wall.side == "top":
                    self.velocity.y *= -1
                else:
                    self.velocity.x *= -1

            # Ball missed
            if self.rect.y > paddle.rect.bottom:
                sprites.add(
                    Explosion(
                        "BLOCK_EXPLOSION_IMAGES", self.rect.centerx, self.rect.centery
                    )
                )
                balls.remove(self)
                self.kill()

        # Fire powerup timedown
        if self.fire > 0:
            self.fire -= 1
            pygame.draw.circle(
                screen, settings.get_random_color(), self.rect.center, 10, 2
            )

    def isCollidingHorizontally(self, block: pygame.sprite.Sprite) -> bool:
        return (
            self.rect.collidepoint(block.rect.x - 9, block.rect.centery)
            or self.rect.collidepoint(block.rect.x - 9, block.rect.centery + 9)
            or self.rect.collidepoint(block.rect.x - 9, block.rect.centery - 9)
            or self.rect.collidepoint(block.rect.right + 9, block.rect.centery)
            or self.rect.collidepoint(block.rect.right + 9, block.rect.centery + 9)
            or self.rect.collidepoint(block.rect.right + 9, block.rect.centery - 9)
        )


class Wall(pygame.sprite.Sprite):
    def __init__(self, side: str) -> None:
        super().__init__()

        # Image and positioning
        self.side = side
        if side == "top":
            self.image = pygame.Surface((1366, 12))
        else:
            self.image = assets.WALL_IMAGE
        self.image.set_colorkey(settings.BLACK)
        self.rect = self.image.get_rect()
        if side == "right":
            self.rect.topleft = pygame.Vector2(settings.WIDTH - 12, 0)
        else:
            self.rect.topleft = pygame.Vector2(0, 0)


class Fire(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()

        # Image and positioning
        self.image = pygame.Surface((2, 10))
        self.image.fill(settings.RED)
        self.image.set_colorkey(settings.BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = pygame.Vector2(x, y)

    def update(self):
        self.rect.centery -= 5
        block = pygame.sprite.spritecollideany(self, blocks)
        if block:
            sprites.remove(self)
            self.kill()
            sprites.add(FireExplosion(self.rect.centerx, self.rect.y))
        if self.rect.y < 0:
            sprites.remove(self)
            self.kill()


class Paddle(pygame.sprite.Sprite):
    def __init__(self) -> None:
        super().__init__()

        # Image and positioning
        self.width = settings.PADDLE_WIDTH
        self.image = pygame.transform.scale(
            assets.PADDLE_IMAGES[0], (self.width, settings.PADDLE_HEIGHT)
        )
        self.image.fill(settings.WHITE)
        self.image.set_colorkey(settings.BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = pygame.Vector2(settings.WIDTH / 2, settings.HEIGHT - 100)

        # Animation frame counter
        self.counter = 0

        # Powerups
        self.magnet = 0
        self.fires = 0

    def update(self) -> None:
        # Animation loop
        if self.counter >= 36:
            self.counter = 0
        else:
            self.image = pygame.transform.scale(
                assets.PADDLE_IMAGES[self.counter], (self.width, 16)
            )
            self.image.set_colorkey(settings.BLACK)
            self.counter += 1
            temp = self.rect.center
            self.rect = self.image.get_rect()
            self.rect.center = temp

        if self.magnet > 0:
            self.magnet -= 1

    def get_smaller(self) -> None:
        if self.width > 40:
            for i in range(paddle.width // 40):
                sprites.add(
                    Explosion(
                        "PADDLE_EXPLOSION_IMAGES",
                        paddle.rect.centerx - i * 20,
                        paddle.rect.centery - 7,
                    ),
                    Explosion(
                        "PADDLE_EXPLOSION_IMAGES",
                        paddle.rect.centerx + i * 20,
                        paddle.rect.centery - 7,
                    ),
                )
            self.width -= 40
        else:
            pygame.quit()

    def fire(self):
        sprites.add(Fire(self.rect.x, self.rect.y), Fire(self.rect.right, self.rect.y))


class Target(pygame.sprite.Sprite):
    def __init__(self, image: pygame.Surface, life: int, x: int, y: int) -> None:
        super().__init__()

        # Image and positioning
        self.image = image
        self.image.set_colorkey(settings.BLACK)
        self.rect = self.image.get_rect()
        self.rect.topleft = x, y
        self.life = life

    def destroy(self):
        pass


class Block(Target):
    def __init__(self, image: pygame.Surface, x: int, y: int) -> None:
        super().__init__(image, 1, x, y)

    def destroy(self):
        sprites.add(
            Explosion("BLOCK_EXPLOSION_IMAGES", self.rect.centerx, self.rect.centery)
        )
        blocks.remove(self)
        self.kill()

        global score, brick_score
        score += brick_score * 10

        # Randomly drop powerups
        drop_chance = random.random()
        if drop_chance < 0.2:
            powerups.add(WidthIncreasePowerUp(self.rect.centerx, self.rect.centery))
        elif drop_chance < 0.4:
            powerups.add(WidthDecreasePowerUp(self.rect.centerx, self.rect.centery))


class Brick(Target):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(assets.BRICK_IMAGES[1], 2, x, y)

    def destroy(self):
        global score, brick_score
        if self.life == 2:
            sprites.add(
                Explosion("PUFF_SMOKE_IMAGES", self.rect.centerx, self.rect.centery)
            )
            self.life = 1
            self.image = assets.BRICK_IMAGES[0]
            score += 5
        else:
            sprites.add(
                Explosion(
                    "BRICK_EXPLOSION_IMAGES", self.rect.centerx, self.rect.centery
                )
            )
            # Randomly drop powerups
            drop_chance = random.random()
            if drop_chance < 0.2:
                powerups.add(WidthIncreasePowerUp(self.rect.centerx, self.rect.centery))
            elif drop_chance < 0.4:
                powerups.add(WidthDecreasePowerUp(self.rect.centerx, self.rect.centery))
            blocks.remove(self)
            self.kill()
            score += brick_score * 10


class Lava(Target):
    def __init__(self, x: int, y: int) -> None:
        self.counter = 0
        super().__init__(pygame.Surface((48, 24)), 1, x, y)

    def update(self) -> None:
        screen.blit(assets.LAVA_IMAGES[self.counter], self.rect.topleft)
        self.counter += 1
        if self.counter == 17:
            self.counter = 0

    def destroy(self) -> None:
        global score, brick_score
        sprites.add(FireExplosion(self.rect.centerx, self.rect.centery))
        blocks.remove(self)
        self.kill()
        score += brick_score * 100


class LevelText(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        # Image and positioning
        self.image = font.render("Level {}".format(level), True, settings.WHITE)
        self.rect = self.image.get_rect()
        self.rect.centerx, self.rect.top = 0, settings.HEIGHT
        self.distance = math.sqrt(settings.WIDTH**2 + settings.HEIGHT**2)
        self.displacement = 0
        self.velocity = pygame.Vector2()
        sprites.add(self)

    def update(self):
        self.displacement = math.sqrt(self.rect.centerx**2 + self.rect.centery**2)
        self.offset = abs(self.displacement - self.distance / 2)
        self.velocity.x = self.offset * 16 / 60 + 1
        self.velocity.y = -(self.offset * 9 / 60 + 1)
        if self.velocity.x < 1:
            self.velocity.x = 1
        if self.velocity.y > -1:
            self.velocity.y = -1
        self.rect = self.rect.move(self.velocity)
        if self.rect.bottom < 0:
            self.kill()
            sprites.remove(self)


def display_splash_screen() -> None:
    title_animation.update()
    title_animation.draw(screen)


def load_sprites() -> None:
    # Sprites Group
    global sprites
    sprites = pygame.sprite.Group()

    # Walls
    global walls
    walls = pygame.sprite.Group()
    for side in ("top", "left", "right"):
        walls.add(Wall(side))

    # Paddle
    global paddle
    paddle = Paddle()
    sprites.add(paddle)

    # Balls
    global balls
    balls = pygame.sprite.Group()
    balls.add(Ball(paddle.rect.centerx, paddle.rect.y - 12))

    # Blocks
    global blocks
    blocks = pygame.sprite.Group()

    # Powerup Sprites
    global powerups
    powerups = pygame.sprite.Group()


def next_level() -> None:
    global level
    level += 1
    # Generate random level instead of loading from file
    generate_random_level()


def generate_random_level() -> None:
    # Clear existing blocks
    for block in blocks:
        blocks.remove(block)
        block.kill()
    
    # Generate random blocks
    rows = 8
    cols = 28
    for i in range(rows):
        for j in range(cols):
            # Randomly choose block type
            block_type = random.choices(["normal", "strong", "none"], weights=[0.5, 0.2, 0.3])[0]
            if block_type == "normal":
                # Add normal block (1-hit)
                index = random.randint(0, 24)
                blocks.add(Block(assets.BLOCK_IMAGES[index], 48 * j + 12, 24 * i + 12))
            elif block_type == "strong":
                # Add strong block (2-hit)
                blocks.add(Brick(48 * j + 12, 24 * i + 12))
    
    # Reset ball to initial position
    for ball in balls:
        balls.remove(ball)
        ball.kill()
    new_ball = Ball(paddle.rect.centerx, paddle.rect.y - 12)
    balls.add(new_ball)
    
    # Show level text
    LevelText()


def __main__() -> None:
    # Initialize pygame
    pygame.init()

    # Screen
    global screen
    screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), 64)

    # Title
    pygame.display.set_caption("Breakout!")

    # Font
    global font
    font = pygame.font.Font(path.join("assets", "ToThePointRegular.ttf"), 100)

    # 'Click to Continue'
    continue_text = font.render("CLICK TO CONTINUE", True, settings.WHITE)
    continue_rect = continue_text.get_rect()
    continue_rect.center = pygame.Vector2(settings.CENTER[0], settings.HEIGHT - 300)

    # Level
    global level
    level = 0

    # Score Rect
    global score
    score = 0
    global brick_score
    brick_score = 1
    score_text = font.render(str(score), True, settings.WHITE)
    score_rect = pygame.Rect(24, 0, 400, 100)

    # Clock
    clock = pygame.time.Clock()

    # Title Animations
    global title_animation
    title_animation = pygame.sprite.GroupSingle()
    title_animation.add(Animation(settings.WIDTH / 2, 200))

    load_sprites()

    # Game Loop
    global running
    running = True

    global game_started
    game_started = False

    global game_paused
    game_paused = False

    global fadeout, alpha
    black_screen = pygame.Surface((settings.WIDTH, settings.HEIGHT)).convert()
    black_screen.fill(settings.BLACK)
    fadeout = False
    alpha = 0

    # Load first level from file
    def load_first_level():
        # 手动创建第一关布局，确保砖块完整
        # 创建一个网格布局的砖块
        rows = 5
        cols = 10
        start_x = (settings.WIDTH - cols * 48) // 2
        start_y = 80
        
        for i in range(rows):
            for j in range(cols):
                x = start_x + j * 48 + 12
                y = start_y + i * 24 + 12
                # 交替创建普通砖块和强化砖块
                if (i + j) % 2 == 0:
                    index = random.randint(0, 24)
                    blocks.add(Block(assets.BLOCK_IMAGES[index], x, y))
                else:
                    blocks.add(Brick(x, y))

    while running:
        screen.blit(assets.BACKGROUND_IMAGE, (0, 0))
        if not game_started:
            display_splash_screen()
            screen.blit(continue_text, continue_rect)
        elif fadeout:
            black_screen.set_alpha(alpha)
            screen.blit(black_screen, (0, 0))
            alpha += 4
            if alpha > 255:
                fadeout = False
                alpha = 0
                load_sprites()
                # Load first level from file
                load_first_level()
                level += 1
        else:
            if len(blocks) == 0:
                generate_random_level()

            # If all balls are lost, respawn 1 and shorten the paddle
            if len(balls) == 0:
                paddle.get_smaller()
                paddle.update()
                new_ball = Ball(paddle.rect.centerx, paddle.rect.y - 5)
                balls.add(new_ball)

            # The score
            score_text = font.render(str(score), True, settings.WHITE)

            if not game_paused:
                # Update sprites
                sprites.update()
                powerups.update()
                balls.update()
                walls.update()
                blocks.update()

            # Draw/Render sprites
            # The left and right curvatures of the paddle
            screen.blit(assets.PADDLE_LEFT, (paddle.rect.x - 4, paddle.rect.y))
            screen.blit(assets.PADDLE_RIGHT, (paddle.rect.right - 8, paddle.rect.y))

            # The sprites
            walls.draw(screen)
            blocks.draw(screen)
            sprites.draw(screen)
            balls.draw(screen)
            powerups.draw(screen)
            screen.blit(score_text, score_rect)

            # Draw pause text if paused
            if game_paused:
                pause_text = font.render("PAUSED", True, settings.WHITE)
                pause_rect = pause_text.get_rect()
                pause_rect.center = settings.CENTER
                screen.blit(pause_text, pause_rect)

        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_started and not fadeout:
                        game_paused = not game_paused
                    else:
                        running = False
            elif event.type == pygame.MOUSEMOTION:
                if game_started and not fadeout and not game_paused:
                    paddle.rect.centerx = pygame.mouse.get_pos()[0]
                    if paddle.rect.x < 0:
                        paddle.rect.x = 0
                    elif paddle.rect.right > settings.WIDTH:
                        paddle.rect.right = settings.WIDTH
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if not game_started:
                    game_started = True
                    fadeout = True
                elif not game_paused:
                    for ball in balls:
                        ball.moving = True

        # Flip the screen
        pygame.display.flip()

        # Clock Tick
        clock.tick(settings.FPS)

    # Quit Game
    pygame.quit()


if __name__ == "__main__":
    __main__()
