from cmu_graphics import *
from PIL import Image 
import os, pathlib 

def openImage(fileName):
    imagePath = os.path.join(folder, fileName)
    return Image.open(os.path.join(pathlib.Path(__file__).parent, imagePath))

# CITATION: All of these images were generated with DALLE-3 using my own prompts
# https://openai.com/dall-e-3

folder = 'icons'
app.smallAlien = openImage('smallAlien.png')
app.smallAlien = CMUImage(app.smallAlien)

app.mediumAlien = openImage('mediumAlien.png')
app.mediumAlien = CMUImage(app.mediumAlien)

app.largeAlien = openImage('largeAlien.png')
app.largeAlien = CMUImage(app.largeAlien)

app.userShip = openImage('userShip.png')
app.userShip = CMUImage(app.userShip)

app.userShipHit = openImage('userShip_hit2.png')
app.userShipHit = CMUImage(app.userShipHit)

app.spaceBackground = openImage('spaceBackground2.png')
app.sapceBackground = app.spaceBackground.resize((800, 600))
app.spaceBackground = CMUImage(app.spaceBackground)

app.asteroidIcon = openImage('asteroid.png')
app.asteroidIcon = CMUImage(app.asteroidIcon)

#load text file for highScore
with open("highScore.txt", "r") as f:
    app.highScore = f.read()
app.highScore = int(app.highScore)

with open("leaderBoard.txt", "r") as f:
    app.leaderBoard = f.read()
app.leaderBoard = int(app.leaderBoard)

#CITATION: I got this gif from https://giphy.com/gifs/pixel-bomb-pixelart-3oEdv87YYSSsrgQTxC; but I did edit it a decent amount
#I am using individual image frames instead of a gif since I painstakingly learned that python refuses to read 
#transparent gifs, so only transparent pngs will work :\
folder = 'explosionFrames'
app.explosionFrames = []
for frameNum in range(1,11):
    frameName = f'Layer{frameNum}.png'
    frame = openImage(frameName)
    frame = CMUImage(frame)
    app.explosionFrames.append(frame)
app.explosionIndex = 0

