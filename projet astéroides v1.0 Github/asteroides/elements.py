import pygame
from pygame.math import Vector2
from pygame.transform import rotozoom
from random import randint

class Animation:
    EST = Vector2(1,0)
    def __init__(self,image1,son,position:tuple, vitesse:tuple,image2=None,direction=Vector2(1,0)):
        #image est de type Surface
        self.image1 = image1
        self.image2 = image2
        #son
        self.son = son
        #taille de l'image
        self.taille = self.image1.get_width()
        #rayon du cercle circonscrit à l'image
        self.rayon = self.image1.get_width()/2
        #position du csg de l'image dans le repère de la fenêtre
        self.position = Vector2(position)
        #direction = vecteur vers l'EST à l'état initial
        self.direction = direction
        #rectangle (de type Rect) entourant l'image
        self.rectangle = \
        pygame.Rect(self.position.x,self.position.y,self.rayon,self.rayon)
        #centre de l'image
        self.centre = self.position + Vector2(self.rayon)
        #vitesse de déplacement de l'Animation
        self.vitesse = Vector2(vitesse)

    def deplacer(self,largeur,hauteur,toujours_dans_l_ecran = True):
        #déplacer l'objet
        self.position += self.vitesse

        #toujours mettre dans l'écran les objets si toujours_dans_l_ecran = True
        if toujours_dans_l_ecran:
            self.position.x = (self.position.x + self.rayon*2) % \
                              (largeur + self.rayon*2) - self.rayon*2
            self.position.y = (self.position.y + self.rayon*2) % \
                              (hauteur + self.rayon*2) - self.rayon*2

        #mettre à jour le centre et le retangle dans lequel est l'objet
        self.centre = self.position + Vector2(self.rayon)
        self.rectangle = pygame.Rect(self.position.x,self.position.y,
        self.rayon,self.rayon)

    def dessiner(self,fenetre):
        '''
        affiche une image à l'écran.
        Cette fonction ne prends pas en compte certains paramètres,
        comme la rotation, c'est pourquoi
        la plupart des objets ont leur propre foction déplacer
        '''
        fenetre.blit(self.image1, self.position)

    def entrer_en_collision_avec(self, other):
        '''
        renvoie vrai si il y a une collision entre self et other, faux sinon
        '''
        distance = self.centre.distance_to(other.centre)
        return distance < self.rayon + other.rayon

    def direction_vers(self,other):
        """
        Retourne la direction vers la position de other
        """
        direction = Vector2(other.position[0]-self.position[0],other.position[1]-self.position[1])
        #éviter la division par 0
        if direction[0]+direction[1] == 0:
            return self.direction
        else:
            #diviser pour avoir des nombres compris entre 0 et 1
            direction /= (abs(direction[0])+abs(direction[1]))
            return direction

class Vaisseau(Animation):
    def __init__(self,vaisseau_off,son_acc,position,vaisseau_on):
        super().__init__(vaisseau_off,son_acc,position,(0,0),vaisseau_on)
        #Nombre de vies
        self.nb_vies = 20
        #direction Est
        self.direction = Vector2(1,0)
        #acceleration : vrai si le vaisseau est en train d'accélérer, faux sinon
        #modifier cette variable permet de faire accélérer/décélérer le vaisseau
        #sans appeler la fonction accelerer()
        self.accelere = False
        #coeff acceleration
        self.qte_acc = 0.2
        #coeff friction
        self.coeff_friction = 0.95
        #coeff angle
        self.delta_angle = 1
        #taille vaisseau
        self.taille_vaisseau = Vector2(90,90)
        #score
        self.score = 0
        #nombre max de missiles transportables
        self.qte_missiles = 25
        #nombre de missiles tirés
        self.missiles = []
        #vitesse maximale
        self.vitesse_max = 14
        #le vaisseau sera invincible pendant les self.invisibilité prochaines frames
        self.invisibilité = 0
        #faux si le vaisseau n'a pas explosé, vrai sinon
        self.mort = False

    def accelerer(self):
        """
        fais accélérer le vaisseau
        """
        self.accelere = True
        #modifie la vitesse
        self.vitesse += self.qte_acc*self.direction

        #calcul de la vitesse
        #(self.vitesse est un objet de type Vector2, pas un nombre !)
        vitesse = abs(self.vitesse[0] * self.direction[0])\
                  + abs(self.vitesse[1] * self.direction[1])

        #ne pas dépasser la vitesse maximale
        if vitesse > self.vitesse_max:
            self.vitesse = Vector2((self.vitesse_max) * self.direction[0],\
                                   (self.vitesse_max) * self.direction[1])

        #jouer le son accélération
        self.son.play()

    def decelerer(self):
        """
        fais décélérer le vaisseau
        """
        self.accelere = False

        #arrêter le vaisseau si il est presque arrêté
        if abs(self.vitesse[0]) < 0.1:
            self.vitesse[0] = 0
        elif abs(self.vitesse[1]) < 0.1:
            self.vitesse[1] = 0

        #décélérer
        self.vitesse = [self.vitesse[0]*self.coeff_friction,\
        self.vitesse[1]*self.coeff_friction]

        #arrête progressivement le son accélération
        self.son.fadeout(1000)

    def tourner(self,vitesse):
        """
        fais tourner le vaisseau à la vitesse "vitesse"

        si sens > 0, le vaisseau tourne à droite - et inversement
        """
        self.direction.rotate_ip(vitesse*self.delta_angle)

    def dessiner(self,fenetre):
        """
        dessine le vaisseau à l'écran
        """
        #mettre l'image dans la bonne direction
        angle = self.direction.angle_to(Animation.EST)
        self.rot_image1 = rotozoom(self.image1, angle, 1.0)
        self.rot_image2 = rotozoom(self.image2, angle, 1.0)

        #mettre à la bonne position
        taille_rot_vaisseau = Vector2(self.rot_image1.get_size())
        self.blit_position = self.position - \
        (taille_rot_vaisseau - self.taille_vaisseau)*0.5

        #afficher le vaisseau qui accélère ou non
        if self.accelere:
            fenetre.blit(self.rot_image2,self.blit_position)
        else:
            fenetre.blit(self.rot_image1, self.blit_position)

    def tirer(self,image_missile,son_tir):
        """
        permet de tirer un missile
        les missiles sont ajoutés à la liste self.missiles
        """
        if self.qte_missiles > 0:
            #créer 5 missiles dans 5 directions différentes
            amplitude = 10
            self.tourner(-amplitude*2)
            
            for i in range (5):
                #crée un missile et l'ajoute à self.missiles
                self.missiles.append (Missile(image_missile,son_tir,
                        self.position,self.vitesse,
                        Vector2(self.direction[0],self.direction[1])))

                #modifier la position du missile
                #pour qu'il apparaisse au milieu de vaisseau
                self.missiles[-1].position[0] += self.taille_vaisseau[0]/2 -5
                self.missiles[-1].position[1] += self.taille_vaisseau[1]/2 -5

                #modifier la vitesse du missile
                self.missiles[-1].vitesse = (self.vitesse[0] + self.direction[0]*5,\
                self.vitesse[1] + self.direction[1]*5)

                #tourner le vaisseau
                self.tourner(amplitude)

            #remettre le vaisseau dans sa position initiale
            self.tourner(-amplitude*3)

            #retire un missiles du nbre de missiles disponible
            self.qte_missiles -= 5

            #joue le son d'un missile tiré
            son_tir.play()

class Asteroide(Animation):
    def __init__(self, image_asteroide, son_explosion, position, vitesse, vies, suivant):
        super().__init__(image_asteroide,son_explosion,position,vitesse)
        self.vies = vies
        #image qui sera associée aux nouveaux astéroides créés
        #lorsque cet astéroide disparaitra:
        self.suivant = suivant

class Missile(Animation):
    def __init__(self, image_missile,son_missile,position,vitesse,direction):
        super().__init__(image_missile,son_missile,position,vitesse,direction=direction)

    #déplacement des missiles
    def deplacer(self):
        self.position += self.vitesse
        self.centre = self.position + Vector2(self.rayon)
        self.rectangle = pygame.Rect(self.position.x,self.position.y,
            self.rayon,self.rayon)

    #faire apparaitre les missiles à l'écran
    def dessiner(self,fenetre):
        angle = self.direction.angle_to(Animation.EST)
        self.rot_image1 = rotozoom(self.image1, angle, 1.0)
        taille_rot_vaisseau = Vector2(self.rot_image1.get_size())
        fenetre.blit(self.rot_image1,self.position)


class Soucoupe (Animation):
      def __init__(self, image_soucoupe,son_soucoupe,position,vitesse,vies):
        super().__init__(image_soucoupe,son_soucoupe,position,vitesse)
        self.vies = vies
        self.prochain_missile = 400 #prochain "méchant missile" tiré par la soucoupe

























