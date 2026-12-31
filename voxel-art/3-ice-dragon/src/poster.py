"""poster: one frame of the loop at 1440 px"""
import render,final,motion as Mo,rig
from PIL import Image
Image.fromarray(final.frame(render.Stage(),129/Mo.FPS,ss=3,W=1440)).save(rig.M.ROOT+'/poster.png',optimize=True)
