from pygame.image import load
from pygame.mixer import Sound
from pygame import Color
from pygame.math import Vector2

def charger_image(nom):
    """
    charger une image de l'ordinateur
    """
    chemin = "../ressources/images/{}.png".format(nom)
    #l'image chargée est de type Surface
    surface = load(chemin)
    return surface.convert_alpha()

def charger_son(nom):
    """
    charger un son de l'ordinateur
    """
    chemin = "../ressources/sons/{}.wav".format(nom)
    return Sound(chemin)

def afficher(fenetre,texte,font,couleur=Color("white"),x=220,y=30):
    """
    afficher un texte à l'écran

    paramètres
    ----------
    fenetre = infos sur la fenêtre
    texte = contenu du texte
    font = parmet de changer la taille et la police du texte
    couleur = couleur du texte : ex(255,0,126)
    x = abscisse x du texte
    y = ordonée y du texte
    """
    #création du texte
    surf = font.render(texte, True, couleur)
    #emplacement du texte
    rect = surf.get_rect()
    #centre du texte
    rect.center = Vector2(x,y)
    #affichage du texte
    fenetre.blit(surf, rect)

def dans_l_ecran(other,LARGEUR,HAUTEUR):
    """
    retourne vrai si other est dans l'écran, faux sinon
    """
    return not (other.position.x < 0 or \
               other.position.x > LARGEUR or \
               other.position.y < 0 or \
               other.position.y > HAUTEUR)

def direction_vers(x,y,x2,y2):
    """
    Retourne la direction de (x,y) vers (x2,y2)
    """
    direction = Vector2(x2-x,y2-y)
    #éviter la division par 0
    if direction[0]+direction[1] == 0:
        return self.direction
    else:
        #diviser pour avoir des nombres compris entre 0 et 1
        direction /= (abs(direction[0])+abs(direction[1]))
        return direction

