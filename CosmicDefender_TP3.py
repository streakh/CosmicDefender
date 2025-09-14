#!/usr/bin/env python3
"""
termProject3.py
"""
__author__ = "Streak Honey"
__version__ = "2023-12-05"
__title__ = 'Cosmic Defender'

from cmu_graphics import *
from loadImages import *
import math
import random
import copy

######################################## OOP CLASSES ########################################
class Button:
    def __init__(self, x, y, width, height, fill, border, message, fontSize, fontColor):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.fill = fill
        self.border = border
        self.message = message
        self.fontSize = fontSize
        self.fontColor = fontColor
        #font is included in deliverables
        #CITATION: This font is from https://www.1001fonts.com/joystix-font.html
        self.font = 'Joystix'
    
    def draw(self):
        drawRect(self.x, self.y, self.width, self.height, fill = self.fill, border = self.border, borderWidth=4)
        drawLabel(self.message, self.x + self.width/2, self.y + self.height/2, size = self.fontSize, 
                  fill = self.fontColor, font = self.font)
    
    def isClicked(self, x, y):
        if x > self.x and x < self.x+self.width and y > self.y and y < self.y + self.height:
            return True

class Cannon:
    def __init__(self, x, y, image, hitImage):
        self.xpos = x
        self.ypos = y
        self.speed = 5
        self.width = 50
        self.height = 47
        self.bullets = []
        self.health = 100
        self.score = 0
        self.image = image
        self.hitImage = hitImage
        self.damage = 25
        self.powerUps = ['Health Regen', 'Speed Boost', 'Bunker Rebuild']
        self.isHit = False

    def move(self, direction):
        self.xpos += (self.speed*direction)

    def takeHit(self, shooter):
        if isinstance(shooter, Alien) or isinstance (shooter, Asteroid):
            self.health -= shooter.damage
            self.xpos += 5
            self.isHit = True

    def unshake(self):
        self.xpos -= 5
        self.isHit = False
    
    def giveHit(self, enemy):
        if isinstance(enemy, Alien):
            self.score += enemy.value

    def draw(self):
        if self.isHit == False:
            drawImage(self.image, self.xpos, self.ypos, align = 'center', width = self.width, height = self.height)
        else:
            drawImage(self.hitImage, self.xpos, self.ypos, align = 'center', width = self.width, height = self.height)

    #power-ups
    def healthRegen(self):
        self.health = 100
    
    def speedBoost(self):
        self.speed += 2.5
    

class Alien:
    def __init__(self, x, y, image):
        self.xpos = x
        self.ypos = y
        self.bullets = []
        self.xspeed = 0
        self.yspeed = 0
        self.damage = 0
        self.image = image
        self.width = 0
        self.height = 0

    def moveX(self, direction):
        self.xpos += (self.xspeed*direction)

    def moveY(self, direction):
        self.ypos -= (self.yspeed*direction)

    def levelUp(self, level):
        self.damage *= (1.1*level-1)
    
    def draw(self):
        drawImage(self.image, self.xpos, self.ypos, align = 'center', width = self.width, height = self.height)

    def __eq__(self, other):
        #for check that currentEnemy != enemy
        return isinstance(other, Alien) and self.xpos == other.xpos and self.ypos == other.ypos
    
    def fireBullet(self):
        #1 percent chance of randomly firing every step
        #would be 30 checks per second, correlate to a fire roughly every 3.3 seconds
        probability = 1
        num = random.randint(0,100)
        if  num < probability:
            newBullet = Bullet(self.xpos, self.ypos)
            self.bullets.append(newBullet)
    
    def __repr__(self):
        #for debugging and testing purposes
        return f'Enemy at x:{self.xpos}, y:{self.ypos}'

class Small(Alien):
    def __init__(self, x, y, image):
        super().__init__(x, y, image)
        self.xspeed = 10
        self.yspeed = 5
        self.width = 25
        self.height = 24
        self.bullets = []
        self.movements = [(-1, -1), (1, -1), (0, -1)]
        self.damage = 10
        self.value = 10
        self.image = image

class Medium(Alien):
    def __init__(self, x, y, image):
        super().__init__(x, y, image)
        self.xspeed = 8
        self.yspeed = 4
        self.width = 28
        self.height = 30
        self.bullets = []
        self.movements = [(-1, -1), (1, -1), (0, -1)]
        self.damage = 20
        self.value = 20
    
class Large(Alien):
    def __init__(self, x, y, image):
        super().__init__(x, y, image)
        self.xspeed = 5
        self.yspeed = 2
        self.width = 40
        self.height = 40
        self.bullets = []
        self.movements = [(-1, -1), (1, -1), (0, -1)]
        self.damage = 30
        self.value = 30


class Bunker:
    def __init__(self, x, y):
        self.xpos = x
        self.ypos = y
        self.health = 160
        self.rows = 4
        self.cols = 8
        self.layout = [([True] * self.cols) for row in range(self.rows)]
        self.width = 80
        self.height = 40
        self.leftEdge = self.xpos - self.width/2
        self.topEdge = self.ypos - self.height/2
    
    def takeHit(self, shooter):
        if isinstance(shooter, Alien) or isinstance (shooter, Cannon):
            self.health -= 5
    
    def removeCell(self, row, col):
        self.layout[row][col] = False

class Bullet:
    def __init__(self, x, y):
        self.xpos = x
        self.ypos = y
        self.speed = 8.5
        self.height = 10
        self.width = 2
    
    def moveUp(self):
        self.ypos -= self.speed

    def moveDown(self):
        self.ypos += self.speed

    def __eq__(self, other):
        if isinstance(other, Bullet):
            return int(self.ypos) == int(other.ypos)
        elif isinstance (other, int):
            return int(self.ypos) == other
        
    def __repr__(self):
        return f'Bullet at x:{self.xpos}, y:{self.ypos}'
    
    def draw(self, fill):
        drawRect(self.xpos, self.ypos, self.width, self.height, fill = fill)

class Asteroid:
    def __init__(self, startX, endX, endY, image):
        self.xpos = startX
        self.startX = startX
        self.endX = endX
        self.ypos = 0
        self.speed = 4
        #radius exists solely for collision purposes, since the image is a square
        self.radius = 25.5
        self.damage = 100
        self.health = 100
        self.endY = endY
        self.image = image
        self.width = 50
        #movement varaibles for calculating trajectory
        self.xdiff = self.endX - self.startX
        self.totalSteps = self.endY/self.speed
        self.xMove = self.xdiff / self.totalSteps
    
    def move(self):
        #syncs movement in x and y direction, ensuring it reaches bottom of screen
        self.totalSteps = self.endY/self.speed
        self.xMove = self.xdiff / self.totalSteps
        self.xpos += (self.xMove)
        self.ypos += (self.speed)
    
    def takeHit(self, shooter):
        if isinstance(shooter, Cannon):
            self.health -= shooter.damage
        
    def slow(self):
        self.speed -= 0.75

    
    def draw(self):
        drawImage(self.image, self.xpos, self.ypos, align = 'center', width = self.width, height = self.width)
    
    def drawGuide(self):
        drawLine(self.xpos, self.ypos, self.endX, self.endY, fill = 'white', dashes = (5, 10), opacity = 70, lineWidth=4)
        

######################################## MOVEMENT AND MECHANICS FUNCTIONS ########################################

def generateEnemyGroup(app):
    totalAliens = 5
    split = app.width/totalAliens
    
    for i in range (totalAliens):
        num = random.randint(1, 3)
        if num == 1:
            x = split/2 + split*i
            y = random.randint(70, int(app.height/3))
            newEnemy = Small(x, y, app.smallAlien)
            #double check to ensure enemies cant spawn on eachother
            if isLegalMove(app, newEnemy, x, y):
                app.activeEnemies.append(newEnemy)
        elif num == 2:
            x = split/2 + split*i
            y = random.randint(70, int(app.height/3))
            newEnemy = Medium(x, y, app.mediumAlien)
            if isLegalMove(app, newEnemy, x, y):
                app.activeEnemies.append(newEnemy)
        elif num == 3:
            x = split/2 + split*i
            y = random.randint(70, int(app.height/4))
            newEnemy = Large(x, y, app.largeAlien)
            if isLegalMove(app, newEnemy, x, y):
                app.activeEnemies.append(newEnemy)
    
    #levels up enemies as their spawned in if the level has increased
    if app.level > 1:
        for enemy in app.activeEnemies:
            enemy.levelUp(app.level)
            
def generateAsteroid(app):
    #random chance of asteroid spawning
    #scales with level, so 5% times the current level
    if app.level > 1 or app.enemyWave > 1:
        #can't happen on first wave of level 1
        probability = 5*app.level
        num = random.randint(0, 100)
        if num < probability:
            startX = random.randint(20, app.width-20)
            endX = random.randint(20, app.width-20)
            app.activeAsteroid = Asteroid(startX, endX, app.height, app.asteroidIcon)


def stepBullets(app, char, direction):
    if char.bullets != []:
        if direction == 'up':
                for bullet in char.bullets:
                    bullet.moveUp()
                    if bullet.ypos < 0:
                        char.bullets.remove(bullet)
        elif direction == 'down':
                for bullet in char.bullets:
                    bullet.moveDown()
                    if bullet.ypos > app.height:
                        char.bullets.remove(bullet)


def distance(x0, y0, x1, y1):
    return ((x1 - x0)**2 + (y1 - y0)**2)**0.5

def bulletCollision(app):
    for enemy in app.activeEnemies:
        for bullet in app.user.bullets:
            dist = distance(bullet.xpos, bullet.ypos, enemy.xpos, enemy.ypos)
            if dist <= (enemy.width/2 + bullet.width/2):
                #checks if any bullets collide with enemies
                app.user.bullets.remove(bullet)
                app.activeEnemies.remove(enemy)
                app.user.giveHit(enemy)

        for bullet in enemy.bullets:
            #checks if enemy bullet collides with user
            if (bullet.ypos + bullet.height/2 >= app.user.ypos - app.user.height/2
                and bullet.xpos - bullet.width/2 < app.user.xpos + app.user.width/2
                and bullet.xpos + bullet.width/2 > app.user.xpos - app.user.width/2):
                enemy.bullets.remove(bullet)
                app.user.takeHit(enemy)
                app.showHit = True
                app.hitPopUpTime = app.stepIndex
    if app.activeAsteroid != None:
        for bullet in app.user.bullets:
            #checks if user bullet hits asteroid
            dist = distance(bullet.xpos, bullet.ypos, app.activeAsteroid.xpos, app.activeAsteroid.ypos)
            if dist <= (bullet.height/2 + app.activeAsteroid.radius):
                app.user.bullets.remove(bullet)
                app.activeAsteroid.takeHit(app.user)


def asteroidCheck(app):
    if app.activeAsteroid != None:
        app.activeAsteroid.move()
        if app.activeAsteroid.ypos - app.activeAsteroid.width > app.height:
            #goes out bottom of canvas
            app.activeAsteroid = None
        elif app.activeAsteroid.health <= 0:
            #is shot down
            app.explosionX =  app.activeAsteroid.xpos + app.activeAsteroid.xMove
            app.explosionY = app.activeAsteroid.ypos + app.activeAsteroid.speed*2
            app.showExplosion = True
            app.activeAsteroid = None
            powerUp(app)

    #extra call to avoid it trying to preform actions on app.activeAsteroid after set to None 
    # (cant elif since I want simultaneos checks)
    if app.activeAsteroid != None:
        dist = distance(app.user.xpos, app.user.ypos, app.activeAsteroid.xpos, app.activeAsteroid.ypos)
        if dist <= app.activeAsteroid.radius + app.user.width/2:
            #if asteroid hits user
            app.explosionX =  app.activeAsteroid.xpos + app.activeAsteroid.xMove
            app.explosionY = app.activeAsteroid.ypos + app.activeAsteroid.speed*2
            app.showExplosion = True
            app.user.takeHit(app.activeAsteroid)
        for enemy in app.activeEnemies:
            dist = distance(enemy.xpos, enemy.ypos, app.activeAsteroid.xpos, app.activeAsteroid.ypos)
            if dist <= app.activeAsteroid.radius + enemy.width/2:
                #if asteroid hits enemy
                app.activeEnemies.remove(enemy)
                #slow down asteroid after collision - zero grav physics
                app.activeAsteroid.slow()

def powerUp(app):
    index = random.randrange(0, len(app.user.powerUps))
    app.activePowerUp = app.user.powerUps[index]
    if app.activePowerUp == 'Health Regen':
        app.user.healthRegen()
    elif app.activePowerUp == 'Speed Boost':
        app.user.speedBoost()
    elif app.activePowerUp == 'Bunker Rebuild':
        initializeBunkers(app)
    app.showPowerUp =  True
    app.powerPopUpTime = app.stepIndex


def bunkerCollision(app):
    for bunker in app.activeBunkers:
        for bullet in app.user.bullets:
            cellShot = getCell(bunker, bullet.xpos, bullet.ypos)
            if cellShot != None:
                bunker.removeCell(cellShot[0], cellShot[1])
                app.user.bullets.remove(bullet)
                bunker.takeHit(app.user)
        for enemy in app.activeEnemies:
            for bullet in enemy.bullets:
                cellShot = getCell(bunker, bullet.xpos, bullet.ypos)
                if cellShot != None:
                    bunker.removeCell(cellShot[0], cellShot[1])
                    enemy.bullets.remove(bullet)
                    bunker.takeHit(enemy)
        if app.activeAsteroid != None:
            dist = distance(app.activeAsteroid.xpos, app.activeAsteroid.ypos, bunker.xpos, bunker.ypos)
            hyp = ((bunker.height/2)**2 + (bunker.width/2)**2) ** 0.5
            if dist < app.activeAsteroid.radius + hyp :
                app.explosionX =  app.activeAsteroid.xpos + app.activeAsteroid.xMove
                app.explosionY = app.activeAsteroid.ypos + app.activeAsteroid.speed*2
                app.showExplosion = True
                app.activeBunkers.remove(bunker)
                app.activeAsteroid = None

        #if bunker has no true values left in it, delete the bunker
        isAlive = False
        for row in bunker.layout:
            if True in row:
                isAlive = True
        if isAlive == False:
            app.activeBunkers.remove(bunker)
        

#CITATION: I made this function using the getCell function from unit 5.3.3 Cell Selection on CS Academy; modified for my purposes
#https://academy.cs.cmu.edu/notes/5506

def getCell(bunker, x, y):
    dx = x - bunker.leftEdge
    dy = y - bunker.topEdge
    cellWidth = bunker.width / bunker.cols
    cellHeight = bunker.height / bunker.rows
    row = math.floor(dy / cellHeight)
    col = math.floor(dx / cellWidth)
    if (0 <= row < bunker.rows) and (0 <= col < bunker.cols):
        if bunker.layout[row][col] == True:
            return (row, col)
    return None

def levelCheck(app):
    if app.activeEnemies == [] and app.enemyWave < 3:
        generateEnemyGroup(app)
        generateAsteroid(app)
        app.enemyWave +=1
        #clears user bullets so shots from prev round cant hit ones that just spawned
        app.user.bullets = []
            

    elif app.activeEnemies == [] and app.user.score > 0 and app.enemyWave >= 3:
        #3rd wave is over, so level increases
        app.level+= 1
        app.movementModulator -= 1
        app.enemyWave = 0
        app.user.bullets = []
    

def gameCheck(app):
    if app.user.health <= 0:
        app.gameOver = True
    for enemy in app.activeEnemies:
        if enemy.ypos >= app.height - 100:
            app.gameOver = True
    if app.gameOver == True:
        scoreCheck(app)

def scoreCheck(app):
    if app.user.score > app.highScore:
        app.highScore = app.user.score
        app.user.score = 0
        with open("highScore.txt", "w") as f:
            f.write(str(app.highScore))


def flockingMovement(app, enemy):
    #identify lowest health user object
    userObjects = copy.copy(app.activeBunkers) + [app.user]
    minVal = None
    minObject = None
    for item in userObjects:
        if minVal == None or item.health < minVal:
            minVal = item.health
            minObject = item
    bestMove = None
    #call recusive function with identified object
    return flockingMovementHelper(app, enemy, minObject.xpos, minObject.ypos, enemy.movements, bestMove)


def flockingMovementHelper(app, enemy, targetX, targetY, moveList, bestMove):
    if moveList == [] and bestMove != None:
        return bestMove
    #if it cant move anywhere closer, randomly move side to side until one is free
    elif moveList == [] and bestMove == None:
        val = random.randint(0,1)
        if val == 0:
            bestMove = (1, 0)
        elif val == 1:
            bestMove = (-1, 0)
        return bestMove
    else:
        currentMove = moveList[0]
        #simulate enemy.move() but dont actually move them
        newXpos = enemy.xpos +(enemy.xspeed*currentMove[0])
        newYpos = enemy.ypos + (enemy.yspeed*currentMove[1])
        if isLegalMove(app, enemy, newXpos, newYpos):
            nextDist = distance(newXpos, newYpos, targetX, targetY)
            if bestMove == None or nextDist < distance(enemy.xpos +(enemy.xspeed*bestMove[0]), enemy.ypos + (enemy.yspeed*bestMove[1]), targetX, targetY):
                bestMove = currentMove
        return flockingMovementHelper(app, enemy, targetX, targetY, moveList[1:], bestMove)

def isLegalMove(app, enemy, newX, newY):
    #check to see if move takes object outside canvas
    if (newX + enemy.width/2 > app.width or newX - enemy.width/2 < 0 
        or newY + enemy.height/2 > app.height or newY < 0):
        return False
    
    #check to see if move makes enemy overlap with another
    for otherEnemy in app.activeEnemies:
        if otherEnemy != enemy:
            if (newX + enemy.width/2 >= otherEnemy.xpos - otherEnemy.width/2 and newX - enemy.width/2 <= 
            otherEnemy.xpos + otherEnemy.width/2 and newY + enemy.height/2 >= otherEnemy.ypos - otherEnemy.height/2
            and newY - enemy.height/2 <= otherEnemy.ypos + otherEnemy.height/2):
                return False
    #collision check to see if move puts the alien on top of an active bunker cell
    for bunker in app.activeBunkers:
        if (getCell(bunker, newX + enemy.width/2, newY + enemy.height + bunker.height/bunker.rows) != None
            or getCell(bunker, newX - enemy.width/2, newY + enemy.height + bunker.height/bunker.rows) != None
            or getCell(bunker, newX + enemy.width/2, newY - enemy.height - bunker.height/bunker.rows) != None
            or getCell(bunker, newX - enemy.width/2, newY - enemy.height - bunker.height/bunker.rows) != None):
            return False
    return True
    

######################################## GRAPHICS FUNCTIONS ########################################

#Game initialize
def onAppStart(app):
    app.width = 800
    app.height = 600
    startGame(app)

def startGame(app):
    #game booleans
    app.gameOver = False
    app.gameActive = False
    app.startMenu = True
    app.isPaused = False
    app.showControls = False
    app.maxBullets = False
    app.showExplosion = False
    app.showPowerUp = False
    app.showLine = False
    app.showHit = False
    #user objects
    app.user = Cannon(app.width/2, app.height - 40, app.userShip, app.userShipHit)
    app.activeEnemies = []
    app.activePowerUp = None
    #bunkers
    initializeBunkers(app)
    #misc indicators
    app.stepIndex = 0
    app.level = 1
    app.enemyWave = 0
    app.movementModulator = 10
    app.bulletPopUpTime = None
    app.powerPopUpTime = None
    app.hitPopUpTime = None
    #buttons
    app.playButton = Button(app.width/2 - 50, 195, 120, 50, None, 'white', 'Play', 30, 'white')
    app.controlButton = Button(app.width - 150, app.height - 50, 130, 30, 'white', 'black', 'Controls', 18, 'black')
    app.menuButton = Button(20, app.height - 50, 80, 30, 'white', 'black', 'Menu', 18, 'black')
    app.restartButton = Button(app.width/2 - 100, app.height/2 + 25, 200, 50, 'white', 'black', 'Restart', 30, 'black')
    #Asteroid object
    app.activeAsteroid = None

def initializeBunkers(app):
    #has to be separate from startGame, so I can separately call respawn bunker power-up
    app.splits = app.width/4
    app.bunker1 = Bunker(app.splits/2, app.height-100)
    app.bunker2 = Bunker(app.splits/2 + app.splits, app.height-100)
    app.bunker3 = Bunker(app.splits/2 + 2*app.splits, app.height-100)
    app.bunker4 = Bunker(app.splits/2 + 3*app.splits, app.height-100)
    app.activeBunkers = [app.bunker1, app.bunker2, app.bunker3, app.bunker4]

def onKeyPress(app, key):
    if app.gameActive == True and app.isPaused == False and app.gameOver == False:
        if key == 'right':
            if app.user.xpos < app.width:
                app.user.move(1)
        elif key == 'left':
            if app.user.xpos > app.user.width:
                app.user.move(-1)
        elif key == 'space':
            newBullet = Bullet(app.user.xpos, app.user.ypos)
            if len(app.user.bullets) < 7:
                app.user.bullets.append(newBullet)
            else:
                app.maxBullets = True
                app.bulletPopUpTime = app.stepIndex
            
        elif key == 'a':
            #used for showing asteroids in demo - not for gameplay purposes
            startX = random.randint(20, app.width-20)
            endX = random.randint(20, app.width-20)
            app.activeAsteroid = Asteroid(startX, endX, app.height, app.asteroidIcon)
        
        elif key == 'l':
            #same as 'a', only for demo and testing purposes
            powerUp(app)
        
    if app.gameActive == True and app.gameOver == False:
        if key == 'p' or key == 'escape':
            app.isPaused = not app.isPaused

def onKeyHold(app, keys):
    if app.gameActive == True and app.isPaused == False and app.gameOver == False:
        if ('right' in keys) and ('left' not in keys):
            if app.user.xpos < app.width - app.user.width/2:
                app.user.move(1)
        if ('left' in keys) and ('right' not in keys):
            if app.user.xpos > app.user.width/2:
                app.user.move(-1)

def onMousePress(app, mouseX, mouseY):
    if app.startMenu == True:
        if app.playButton.isClicked(mouseX, mouseY):
            startGame(app)
            app.startMenu = False
            app.gameActive = True
            generateEnemyGroup(app)
            app.enemyWave +=1
        if app.controlButton.isClicked(mouseX, mouseY):
            app.showControls = not app.showControls
    elif app.isPaused == True:
        if app.controlButton.isClicked(mouseX, mouseY):
                app.showControls = not app.showControls
        if app.menuButton.isClicked(mouseX, mouseY):
            scoreCheck(app)
            app.gameActive = False
            app.startMenu = True
            app.isPaused = False
            app.showControls = False
            
    elif app.gameOver == True:
        if app.controlButton.isClicked(mouseX, mouseY):
                app.showControls = not app.showControls
        elif app.menuButton.isClicked(mouseX, mouseY):
            scoreCheck(app)
            app.gameOver = False
            app.gameActive = False
            app.startMenu = True
            app.isPaused = False
            app.showControls = False
        #check for restart button
        elif app.restartButton.isClicked(mouseX, mouseY):
            startGame(app)
            app.startMenu = False
            app.gameActive = True
            generateEnemyGroup(app)
            app.enemyWave +=1
          

def onStep(app):
    if app.gameActive == True and app.gameOver == False and app.isPaused == False:
        app.stepIndex +=1
        stepBullets(app, app.user, 'up')
        for enemy in app.activeEnemies:
            enemy.fireBullet()
            stepBullets(app, enemy, 'down')
            if app.movementModulator > 0:
                if app.stepIndex % app.movementModulator == 0:
                    newMove = flockingMovement(app, enemy)
                    enemy.moveX(newMove[0])
                    enemy.moveY(newMove[1])
            else:#if level is somehow past 10
                newMove = flockingMovement(app, enemy)
                enemy.moveX(newMove[0])
                enemy.moveY(newMove[1])
        asteroidCheck(app)
        bulletCollision(app)
        bunkerCollision(app)
        gameCheck(app)
        levelCheck(app)

    #timer event for too many bullets pop up
        if app.bulletPopUpTime != None and app.stepIndex - app.bulletPopUpTime > 50:
            app.maxBullets = False
        if app.powerPopUpTime != None and app.stepIndex - app.powerPopUpTime > 70:
            app.showPowerUp = False
        if app.activeAsteroid != None:
            if app.stepIndex % 25 == 0:
                app.showLine = not app.showLine
        if app.hitPopUpTime != None and app.stepIndex - app.hitPopUpTime > 5:
            if app.showHit == True:
                app.user.unshake()
            app.showHit = False
            
        
    if app.isPaused == False:
        #explosion frame incriment
        if app.showExplosion == True:
            if app.stepIndex % 5 == 0:
                app.explosionIndex += 1
            if app.explosionIndex >= 10:
                app.showExplosion = False
                app.explosionIndex = 0
        
def drawBullets(char):
    for bullet in char.bullets:
        if isinstance(char, Cannon):
            fill = 'cyan'
        elif isinstance (char, Alien):
            fill = 'pink'
        bullet.draw(fill)

def redrawAll(app):
    if app.startMenu == True:
        drawMenu(app)
    
    if app.gameActive == True:
        drawLevel(app)
        app.user.draw()
        drawBullets(app.user)
        drawEnemies(app)
        drawBunkers(app)
        if app.activeAsteroid != None:
            drawAsteroid(app)
    
    if app.showExplosion == True and app.gameActive == True:
        drawExplosion(app)
    
    if app.gameOver == True:
        drawGameOver(app)
    
    if app.isPaused == True:
        drawPauseMenu(app)
        app.menuButton.draw()

    if app.showControls == True:
        drawControls(app)
    
    if app.maxBullets == True and app.gameActive == True:
        drawMaxBullets(app)
    
    if app.showPowerUp == True and app.gameActive == True:
        drawPowerUp(app)

    

def drawLevel(app):
    drawImage(app.spaceBackground, app.width/2, app.height/2, align='center')

    #score draw
    drawLabel('Score', app.splits/2, 20, size=20, fill = 'white', font = 'Joystix' )
    drawLabel(app.user.score, app.splits/2, 45, size = 20, fill='white', font = 'Joystix')

    #health bar   
    if app.user.health > 0:
        drawRect(app.splits/2 + app.splits - 50, 35, app.user.health, 20, fill = 'red')
        drawLabel(math.ceil(app.user.health), app.splits/2 + app.splits, 45, size = 18, fill = 'white', font = 'Joystix')
    drawLabel('Health', app.splits/2 + app.splits, 20, size = 20, fill = 'white', font = 'Joystix')
    drawRect(app.splits/2 + app.splits - 50, 35, 100, 20, border = 'black', fill = None)

    #level progression label
    levelPercent = app.enemyWave*(100/3) - ((len(app.activeEnemies))*(6.6))
    if levelPercent > 0:
        drawRect(app.splits/2 + 2*app.splits - 50, 35, levelPercent, 20, fill = 'green')
    drawLabel('Level', app.splits/2 + 2*app.splits, 20, size = 20, fill  = 'white', font = 'Joystix')
    drawLabel(app.level, app.splits/2 + 2*app.splits, 45, size = 18, fill = 'white', font = 'Joystix')
    drawRect(app.splits/2 + 2*app.splits - 50, 35, 100, 20, border = 'black', fill = None)

    #HighScore draw
    drawLabel('High Score', app.splits/2 + 3*app.splits, 20, size=20, fill = 'white', font = 'Joystix')
    drawLabel(app.highScore, app.splits/2 + 3*app.splits, 45, size = 20, fill = 'white', font = 'Joystix')

def drawMenu(app):
    drawImage(app.spaceBackground, app.width/2, app.height/2, align='center')
    
    #main menu / start menu
    drawLabel("Cosmic Defender",  app.width/2, 140, size = 30, fill = 'white', font = 'Joystix')

    drawLabel('High Score', app.splits/2 + 3*app.splits, 20, size=20, fill = 'white', font = 'Joystix')
    drawLabel(app.highScore, app.splits/2 + 3*app.splits, 45, size = 20, fill = 'white', font = 'Joystix')

    drawLabel('Score', app.splits/2, 20, size=20, fill = 'white',font = 'Joystix')
    drawLabel(app.user.score, app.splits/2, 45, size = 20, fill = 'white', font = 'Joystix')

    app.playButton.draw()
    app.controlButton.draw()

    drawLabel("< Score Table >",  app.width/2, 300, size = 30, fill = 'white', font = 'Joystix')

    drawImage(app.largeAlien, app.width/2 - 100, 350, align = 'center', width = 50, height = 50)
    drawImage(app.mediumAlien, app.width/2 - 100, 410, align = 'center', width = 44, height = 45)
    drawImage(app.smallAlien, app.width/2 - 100, 480, align = 'center', width = 40, height = 40)
    drawImage(app.asteroidIcon, app.width/2 - 100, 550, align = 'center', width = 50 , height = 50)

    drawLabel('=  30 Points', app.width/2 +40, 350, size = 18, fill = 'white', font = 'Joystix')
    drawLabel('=  20 Points', app.width/2 +40, 410, size = 18, fill = 'white', font = 'Joystix')
    drawLabel('=  10 Points', app.width/2 +40, 480, size = 18, fill = 'white', font = 'Joystix')
    drawLabel('=  Power-Up ', app.width/2 +40, 550, size = 18, fill = 'gold', font = 'Joystix')

def drawEnemies(app):
    if app.activeEnemies != []:
        for enemy in app.activeEnemies:
            enemy.draw()
            drawBullets(enemy)

def drawBunkers(app):
    for bunker in app.activeBunkers:
        for row in range (bunker.rows):
            for col in range (bunker.cols):
                if bunker.layout[row][col] == True:
                    drawBunkerCell(row, col, bunker)    

def drawBunkerCell(row, col, bunker):
    cellWidth = bunker.width / bunker.cols
    cellHeight = bunker.height / bunker.rows
    cellX = bunker.leftEdge + col * cellWidth
    cellY = bunker.topEdge + row * cellHeight
    drawRect(cellX, cellY, cellWidth, cellHeight, fill="teal", border = 'black', borderWidth=1.5)

def drawPauseMenu(app):
    drawRect(0, 0, app.width, app.height, fill = 'black', opacity = 70)
    drawRect(app.width/2 - 50, app.height/2 - 60, 30, 120, fill = 'white')
    drawRect(app.width/2 + 20, app.height/2 - 60, 30, 120, fill = 'white')
    app.controlButton.draw()

def drawGameOver(app):
    drawRect(0, 0, app.width, app.height, fill = 'black', opacity = 75)
    drawLabel('Game Over', app.width/2, app.height/2 - 50, size=60, fill = 'red',
                border = 'black', borderWidth = 2, bold = True, font = 'Joystix')
    app.menuButton.draw()
    app.controlButton.draw()
    app.restartButton.draw()

def drawControls(app):
    drawRect(app.width/2 - app.width/4, app.height/3 + 50, app.width/2, app.height/3, fill = 'White', border = 'black', borderWidth = 8)
    drawLabel('Move Cannon: right & left arrow keys', app.width/2, app.height/2, size = 12, font = 'Joystix')
    drawLabel('Fire Cannon: space bar', app.width/2, app.height/2 + 40, size = 12, font = 'Joystix')
    drawLabel('(Only 7 Active Bullets Allowed)', app.width/2, app.height/2 + 60, size = 10, font = 'Joystix')
    drawLabel('Pause/Resume Game: p or escape', app.width/2, app.height/2 + 100, size = 12, font = 'Joystix')

def drawMaxBullets(app):
    drawRect(app.width/2 - 75, app.height/1.5 - 15, 150, 30, fill = 'red', opacity = 40, border = 'white')
    drawLabel('Max Active Bullets Exceeded', app.width/2, app.height/1.5 - 5, size = 10, fill = 'white')
    drawLabel('Wait For Your Gun to Cool!', app.width/2, app.height/1.5 + 5, size = 10, fill = 'white')

def drawPowerUp(app):
    if app.activePowerUp!= None:
        drawRect(app.width/2 - 75, app.height/2 - 15, 150, 30, fill = 'gold', opacity = 25, border = 'white')
        drawLabel(f'Power Up: {app.activePowerUp}!', app.width/2, app.height/2, size = 12, fill = 'white')

def drawAsteroid(app):
    if app.showLine == True:
        app.activeAsteroid.drawGuide()
    app.activeAsteroid.draw()

def drawExplosion(app):
    if app.explosionIndex <= 9:
        drawImage(app.explosionFrames[app.explosionIndex], app.explosionX, app.explosionY, align = 'center', width = 140, height = 120)


def main():
    runApp()

main() 

