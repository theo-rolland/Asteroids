import pygame
from pygame.transform import rotozoom
from pygame import Color
from pygame.math import Vector2
from utilitaires import charger_image, charger_son, afficher, dans_l_ecran, direction_vers
from elements import Asteroide,Vaisseau,Soucoupe
from random import randint
import random
from math import cos, sin, pi

"""
Sommaire:
- INITIALISER
- DETECTER COLISIONS
- CREER ENNEMIS
- TEXTES & ANIMATIONS
- FAIRE TOURNER LE JEU
"""

class Jeu:
##### attributs de classe #####
    LARGEUR = 1248
    HAUTEUR = 700

###################################
# INITIALISER
###################################

    def __init__(self):
        self._init_pygame()
        self.fenetre = pygame.display.set_mode((Jeu.LARGEUR, Jeu.HAUTEUR))

        #déclanche l'apparition d'ennemis à l'écran
        #à chaque tour de boucle, chaque attribut est diminué de 1
        #lorsqu'un attribut arrive à 0, un évènement se déclanche
        self.prochains_astéroides = 0
        self.prochaine_soucoupe = 2000
        self.prochaine_vague = 4000
        self.taille_prochaine_vague = 3
        self.nbre_vagues_passées = 0

        #charger les images
        self.fonds_ecran = charger_image('bg2')
        self.vaisseau_off = charger_image('ship_off')
        self.vaisseau_on = charger_image('ship_on')
        self.missile = charger_image('missile')
        self.soucoupe = rotozoom(charger_image('soucoupe'),0,0.3)
        self.explosion = charger_image('explosion')

        #charger les images des astéroides de différentes tailles
        self.asteroide = charger_image('asteroid')
        self.asteroide_moyen = rotozoom(self.asteroide,0,0.7)
        self.asteroide_petit = rotozoom(self.asteroide,0,0.5)
        self.asteroide_grand = rotozoom(self.asteroide,0,1.5)
        self.asteroide_géant = rotozoom(self.asteroide,0,2.5)
            #les "missiles méchants" sont comme des astéroides
        self.asteroide_missile = charger_image('missile méchant')

        #charger les sons
        self.son_explosion = charger_son("explosion")
        self.son_acc = charger_son("acceleration")
        self.son_missile = charger_son("fire")
        self.son_soucoupe = charger_son("Spiral")
        self.son_mort = charger_son("die")
        self.son_game_over = charger_son("game_over")
        self.musique = charger_son("musique")

        #horloge pour le rafraîchissement de l'image
        self.horloge = pygame.time.Clock()

        #chager des polices de différentes tailles
        self.font = pygame.font.Font(None,60)
        self.very_small_font = pygame.font.Font(None,25)
        self.small_font = pygame.font.Font(None,35)
        self.medium_font = pygame.font.Font(None,75)
        self.big_font = pygame.font.Font(None,100)

        #Liste d'astéroides
        self.asteroides = []

        #Liste des soucoupes
        self.soucoupes = []

        #Liste des textes temporaires affichés à l'écran
        '''
        [0] = texte
        [1] = taille : [self.very_small_font/self.small_font/self.font/
        self.medium_font/self.big_font]
        [2] = couleur : ex(255,0,126)
        [3] = abscisse x
        [4] = ordonée y
        [5] = déplacement x
        [6] = déplacement y
        [7] = temps d'affichage
        '''
        self.textes = []

        #Liste des explosions affichés à l'écran
        '''
        [0] = taille 
        [1] = abscisse x
        [2] = ordonée y
        [3] = avancement de l'animation
        '''
        self.explosions = []

        #Dico qui associe à chaque type d'astéroide:
        '''
        [0] = son nombre de vies,
        [1] = l'astéroide plus petit que lui,
        [2] = sa vitesse
        [3] = le nbre d'astéroides créés en se brisant
        '''
        self.infos_astéroides = {self.asteroide_géant:[50,self.asteroide_grand,0.4,2],
                             self.asteroide_grand:[30,self.asteroide,0.8,2],
                             self.asteroide:[15,self.asteroide_moyen,1,3,1],
                             self.asteroide_moyen:[3,self.asteroide_petit,2,2],
                             self.asteroide_petit:[1,None,5,0],
                             self.asteroide_missile:[None,None,6,0,0.5]}

        #le vaisseau
        self.vaisseau =  Vaisseau(self.vaisseau_off,self.son_acc,
        (Jeu.LARGEUR//2,Jeu.HAUTEUR//2),self.vaisseau_on)

        #message qui va contenir le texte qui affiche le score et le nombre de vies
        self.message = ""

        #démarrer la musique
        self.musique.play(99999)

    def _init_pygame(self):
        pygame.init()
        pygame.display.set_caption("Asteroides")


###################################
# DETECTER COLISIONS
###################################

    def detecter_collision(self):
        """
        utilise les fonctions ci-dessous pour détecter les différentes collisions
        """
        #collision vaisseau - asteroides/soucoupes
        if self.vaisseau.nb_vies > 0:
            #astéroides
            for i in range (len(self.asteroides)):
                stop = self.collision_vaisseau (self.asteroides[i])
                if stop == True:
                    break
            #soucoupes
            for i in range (len(self.soucoupes)):
                stop = self.collision_vaisseau (self.soucoupes[i])
                if stop == True:
                    break

        #collission missile - asteroides/soucoupes
        i = 0
        while i < (len(self.vaisseau.missiles)):

            #astéroides
            j = 0
            stop = False
            while stop == False and j < (len(self.asteroides)):
                stop = self.collision_missile (self.asteroides[j],i,stop)
                #supprimer l'astéroide s'il n'a plus de vies
                if self.asteroides[j].image1 != self.asteroide_missile and \
                   self.asteroides[j].vies < 1:
                    self.scission(self.asteroides[j])
                    #afficher le score obtenu à l'écran
                    self.textes.append(['+' + str(self.infos_astéroides\
    [self.asteroides[j].image1][0]) + ' points', #nombre de vies initial de l'astéroide
    self.very_small_font, Color(255,255,255), self.asteroides[j].position[0],
    self.asteroides[j].position[1],0,-1,100])
                    #afficher une explosion puis suprimmer
                    self.exploser(self.asteroides[j])
                    del self.asteroides[j]
                    j -= 1
                j += 1

            #soucoupes
            j = 0
            while stop == False and j < (len(self.soucoupes)):
                stop = self.collision_missile (self.soucoupes[j],i,stop)
                #supprimer la soucoupe si elle n'a plus de vies
                if self.soucoupes[j].vies < 1:
                    #afficher le score obtenu à l'écran
                    self.textes.append(['+500 points',
    self.small_font, Color(20,255,40), self.soucoupes[j].position[0]-60,
    self.soucoupes[j].position[1],0,-1,150])
                    #afficher la vie obtenue à l'écran
                    self.textes.append(['+1 vie',
    self.small_font, Color(255,20,150), self.soucoupes[j].position[0]+60,
    self.soucoupes[j].position[1],0,-1,150])
                    #afficher une explosion puis suprimmer
                    self.exploser(self.soucoupes[j])
                    del self.soucoupes[j]
                    self.vaisseau.score += 500
                    self.vaisseau.nb_vies += 1
                    j -= 1
                j += 1
            if stop == False:
                i += 1


    def collision_missile (self,ennemi,i,stop)-> tuple:
        """
        en cas de collision entre un missile et un ennemi, fais le nécessaire

        i est la position du missile dans la liste self.vaisseau.missiles

        retourne vrai si une collision est détectée, faux sinon
        """
        collision = False

        #ne pas détecter les collision si l'ennemi est un "missile méchant"
        if ennemi.image1 == self.asteroide_missile:
            return collision

        if self.vaisseau.missiles[i].entrer_en_collision_avec(ennemi):
            #supprimer le missile
            del self.vaisseau.missiles[i]
            self.vaisseau.qte_missiles += 1
            collision = True

            #augmenter le score
            self.vaisseau.score += 1

            #enlever les vies à l'ennemi
            ennemi.vies -= 1
        return collision


    def collision_vaisseau (self,ennemi)-> bool:
        """
        en cas de collision entre un ennemi et le vaisseau, fais le nécessaire

        retourne vrai si une collision est détectée, faux sinon
        """
        collision = False
        if ennemi.entrer_en_collision_avec(self.vaisseau):
            if self.vaisseau.invisibilité == 0:
                self.vaisseau.nb_vies -= 1
                self.vaisseau.invisibilité = 70

            #ne pas faire reculer le vaisseau si l'ennemi est un "missile méchant"
            if ennemi.image1 != self.asteroide_missile:
                #faire reculer le vaisseau
                direction = self.vaisseau.direction_vers(ennemi)
                self.vaisseau.vitesse[0] = direction[0]*-5
                self.vaisseau.vitesse[1] = direction[1]*-5
                self.vaisseau.deplacer(Jeu.LARGEUR,Jeu.HAUTEUR)

            collision = True
        return collision


###################################
# CREER ENNEMIS
###################################

    def demarrer_creation_ennemis(self):
        """
        CREER TOUS LES ENNEMIS
        en utilisant les fonctions ci-dessous
        """
        # créer soucoupes
        self.prochaine_soucoupe -= 1
        if self.prochaine_soucoupe < 0 :
            self.créer_soucoupe()

        # créer astéroides
        self.prochains_astéroides -= 1
        if self.prochains_astéroides < 0 or len(self.asteroides) == 0:
            for i in range (randint(1,2)):
                self.créer_astéroide()
                self.prochains_astéroides = randint(400,1000)

        ##### créer vagues astéroides #####
        self.prochaine_vague -= 1
        #créer un gros astéroide au début de la vague
        if self.prochaine_vague == 0:
            if randint(1,2) == 1:
                self.créer_astéroide(image = self.asteroide_géant)
            else:
                self.créer_astéroide(image = self.asteroide_grand)

        if self.prochaine_vague < 0 and self.prochaine_vague % 250 == 0:
            self.créer_astéroide()

            #créer la prochaine vague d'astéroide lorsque la précédente est terminée
            if self.prochaine_vague < self.taille_prochaine_vague*-250:
                #afficher texte "ceinture d'astéroides terminée"
                self.textes.append(["Ceinture d'astéroides terminée",self.small_font,
                Color(20,255,20),Jeu.LARGEUR//2,Jeu.HAUTEUR//2,0,-0.6,160])

                #définir caractéristiques de la prochaine vague
                self.prochaine_vague = randint(4000,10000)
                self.taille_prochaine_vague = randint(2+ \
                        self.nbre_vagues_passées*2, 5 + self.nbre_vagues_passées*2)
                self.nbre_vagues_passées += 1
            
        ##### créer les missiles des soucoupes #####
        for soucoupe in self.soucoupes:
            soucoupe.prochain_missile -= 1
            if soucoupe.prochain_missile < 1 and soucoupe.prochain_missile%8 == 0 :
                #mettre le missile à l'endroit du de la soucoupe
                x, y = soucoupe.position[0], soucoupe.position[1]

                #créer un nouvel ennemi (un "missile méchant")
                self.créer_astéroide(self.asteroide_missile,
                            x + soucoupe.rayon, y + soucoupe.rayon//2,
                            direction_vers(x,y,self.vaisseau.position[0],
                                                    self.vaisseau.position[1]))

                #si la vague de missile est terminée, définir quand apparaitra la suivante
                if soucoupe.prochain_missile < -180:
                    soucoupe.prochain_missile = randint(200,600)

    def créer_soucoupe(self):
        """
        créer une soucoupe
        """
        #définir la position et la direction du mouvement de la soucoupe
        position = self.choisir_position_aléatoire(self.soucoupe)

        #créer la soucoupe
        self.soucoupes.append(Soucoupe(self.soucoupe,self.son_soucoupe,
                position,(0,0),100))

        #définir le moment ou va apparaitre la prochaine soucoupe
        self.prochaine_soucoupe = randint(3000,11000)

        #jouer son soucoupe
        self.son_soucoupe.play()

    def choisir_image_new_astéroide(self):
        """
        choisit une image pour un nouvel astéroide
        """
        if randint (1,35) == 1:
            return self.asteroide_géant
        elif randint (1,25) == 1:
            return self.asteroide_grand
        elif randint (1,3) == 1:
            return self.asteroide_moyen
        elif randint (1,6) == 1:
            return self.asteroide_petit
        return self.asteroide

    def choisir_position_aléatoire(self,image:str):
        """
        définir une position aléatoire à l'extérieur de l'écran

        paramètres
        ----------
        image:str
            image représentant l'objet pour lequel
            on veut définir une position aléatoire
        """
        if randint(1,4) == 1:
            x = randint(0,Jeu.LARGEUR)
            y = -image.get_width()
        elif randint(1,3) == 1:
            x = randint(0,Jeu.LARGEUR)
            y = Jeu.HAUTEUR
        elif randint(1,3) == 1:
            x = -image.get_width()
            y = randint(0,Jeu.HAUTEUR)
        else:
            x = Jeu.LARGEUR
            y = randint(0,Jeu.HAUTEUR)
        return (x,y)

    def créer_astéroide(self, image=None, x=None, y=None, direction=None):
        """
        fait apparaitre un nouvel astéroide à l'écran

        paramètres
        ----------
        image:str
            image associée à l'astéroide qui va être créé (elles peuvent être de
            différentes tailles)

        x=None, y=None, direction=None
            position et direction de l'astéroide
        """
        #choisir une image si elle n'est pas déjà choisie
        if image == None:
            image = self.choisir_image_new_astéroide()

        #définir une position aléatoire à l'extérieur de l'écran
        #si une position n'est pas déjà définie
        if x == None or y == None :
            x,y = self.choisir_position_aléatoire(image)

        #s'orienter vers le vaisseau si la direction n'est pas définie
        if direction == None:
            direction = direction_vers(x,y,
                    self.vaisseau.position[0],self.vaisseau.position[1])

        #créer le nouvel astéroide
        self.asteroides.append(Asteroide(image,self.son_explosion,
        (x,y),                                          #position
        (direction[0]*self.infos_astéroides[image][2],
         direction[1]*self.infos_astéroides[image][2]), #vitesse
        self.infos_astéroides[image][0],                #vies
        self.infos_astéroides[image][1]))               #image associée à
                                                        #l'astéroide plus petit

    #scission = division et réduiction de la taille des astéroides
    def scission(self,other):
        """
        créer de nouveaux astéroides plus petits
        """
        #définir la direction du déplacemen et le nombre d'astéroides
        direction = random.uniform(0, 2*pi)
        nbre_astéroides = self.infos_astéroides[other.image1][3]

        #créer les astéroides
        for i in range(nbre_astéroides):
            self.créer_astéroide(other.suivant,
                other.position[0], other.position[1],            #position
                (cos(direction + (2*pi/nbre_astéroides)*i),      #direction
                (sin(direction + (2*pi/nbre_astéroides)*i))))


###################################
# TEXTES & ANIMATIONS
###################################

    def generer_nouveaux_textes(self):
        """
        gérère différents textes ou/et les affiche à l'écran
        """
        #afficher score et vies haut écran
        self.message = "vies:{}  Score:{}".\
        format(self.vaisseau.nb_vies,
        self.vaisseau.score)
        afficher(self.fenetre,self.message,self.font)

        #texte lorsque vague d'astéroides proche
        if self.prochaine_vague == 250:
            self.textes.append(["Ceinture d'atéroides en approche !",self.medium_font,
                            Color(188,0,0),Jeu.LARGEUR//2,-20,0,0.7,250])
        #texte lorsque vague d'astéroides est là
        if self.prochaine_vague == 0:
            self.textes.append(["Ceinture d'atéroides !!",self.big_font,
                            Color(255,20,20),Jeu.LARGEUR//2,-30,0,0.7,200])

    def afficher_textes(self):
        """
        affiche à l'écran tous les textes de la liste self.textes
        """
        i = 0
        for txt in self.textes:
            #afficher les textes
            afficher(self.fenetre,txt[0],txt[1],txt[2],
                         txt[3],txt[4])

            #déplacer les textes
            txt[3] += txt[5]
            txt[4] += txt[6]

            #suprimmer les textes si besoin
            txt[7] -= 1
            if txt[7] < 1:
                del self.textes[i]
            i += 1

    def exploser(self,other):
        """
        créer une animation d'explosion sur other
        """
        self.explosions.append([other.rayon*2,
                                other.position[0], other.position[1], 6])
        if other == self.vaisseau:
            #arrêter les autres sons
            self.vaisseau.son.stop()
            self.son_explosion.stop()
            self.son_acc.stop()
            self.son_missile.stop()
            self.son_soucoupe.stop()
            #jouer sons explosion vaisseau
            self.son_game_over.play()
            self.son_mort.play()
        else:
            self.son_explosion.play()

    def afficher_les_explosions(self):
        """
        [0] = taille 
        [1] = abscisse x
        [2] = ordonée y
        [3] = avancement de l'animation
        """
        for i in range (len(self.explosions)):
            #met l'image de l'explosion à la bonne taille
            image = rotozoom(self.explosion,0,self.explosions[i][0]/102)
            taille = self.explosions[i][0]
            #affiche l'explosion
            self.fenetre.blit(image,(self.explosions[i][1],self.explosions[i][2]),
            pygame.Rect(self.explosions[i][3]//2*taille, 0, taille, taille))
            #ajouter 1 à l'avancement de l'animation
            self.explosions[i][3] += 1

        #suprimmer les explosions terminées
        i = 0
        while i < len(self.explosions):
            if self.explosions[i][3] == 47:
                del self.explosions[i]
                i -= 1
            i += 1

###################################
# FAIRE TOURNER LE JEU
###################################

    def boucle_inf(self):
        while True:
            self._capturer_evt()
            self._mettre_a_jour()
            self._dessiner()


    def _capturer_evt(self):
        
        #### DETECTER LES TOUCHES PRESSEES ####

        for event in pygame.event.get():
            #suprimme la fenêtre de jeu lorsque l'on clique sur
            #la croix en haut à droite
            if event.type == pygame.QUIT :
                quit()
            #la flèche du haut fait accélérer le vaisseau, sauf si il n'a plus de vies
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_UP\
            and self.vaisseau.nb_vies > 0:
                self.vaisseau.accelerer()
            #relacher la flèche du haut fait décélérer le vaisseau
            elif event.type == pygame.KEYUP and event.key == pygame.K_UP\
            and self.vaisseau.nb_vies > 0:
                self.vaisseau.decelerer()
            #appuyer sur espace tire un misile si il y en a encore de disponible
            elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
                if self.vaisseau.nb_vies > 0:
                    self.vaisseau.tirer(self.missile,self.son_missile)

        #faire tourner le vaissau
        dict_touches_pressees = pygame.key.get_pressed()
        if dict_touches_pressees[pygame.K_RIGHT]:
            self.vaisseau.tourner(3)
        elif dict_touches_pressees[pygame.K_LEFT]:
            self.vaisseau.tourner(-3)


    def _mettre_a_jour(self):

        #créer les ennemis
        self.demarrer_creation_ennemis()

        #détecter les collisions
        self.detecter_collision()
        
        ##### DEPLACEMENTS #####

        #faire accélérer ou décélérer le vaisseau
        if self.vaisseau.nb_vies > 0:
            if self.vaisseau.accelere == False :
                self.vaisseau.decelerer()
            else:
                self.vaisseau.accelerer()
        
        #déplacement vaisseau
        self.vaisseau.deplacer(Jeu.LARGEUR,Jeu.HAUTEUR)
        #déplacement missiles
        for i in range (len(self.vaisseau.missiles)):
            self.vaisseau.missiles[i].deplacer()
        #déplacements astéroides & "méchants missiles"
        for asteroide in self.asteroides:
            if asteroide.image1 == self.asteroide_missile:
                asteroide.deplacer(Jeu.LARGEUR,Jeu.HAUTEUR,False)
            else:
                asteroide.deplacer(Jeu.LARGEUR,Jeu.HAUTEUR)
        #déplacements soucoupe
        for soucoupe in self.soucoupes:
            soucoupe.deplacer(Jeu.LARGEUR,Jeu.HAUTEUR)
            #orienter la soucoupe vers le vaisseau
            direction = soucoupe.direction_vers(self.vaisseau)
            soucoupe.vitesse = Vector2(direction[0], direction[1])

        ##### SUPRIMMER CHOSES INUTILES #####
            
        #supprimer les missiles qui sortent de l'écran
        i = 0
        while i < (len(self.vaisseau.missiles)):
            if not dans_l_ecran(self.vaisseau.missiles[i],Jeu.LARGEUR,Jeu.HAUTEUR):
                    del self.vaisseau.missiles[i]
                    self.vaisseau.qte_missiles += 1
                    i -= 1
            i += 1
        #supprimer les méchants missiles qui sortent de l'écran
        i = 0
        while i < (len(self.asteroides)):
            if self.asteroides[i].image1 == self.asteroide_missile:
                if not dans_l_ecran(self.asteroides[i],Jeu.LARGEUR,Jeu.HAUTEUR):
                        del self.asteroides[i]
                        i -= 1
            i += 1

        ##### FIN DE PARTIE #####

        if self.vaisseau.nb_vies < 1 and self.vaisseau.mort == False:
            #afficher les textes de fin de partie
            self.textes.append(["Game over !",self.font,
            Color(255,20,20), Jeu.LARGEUR//2, Jeu.HAUTEUR, 0, -1, 2000])

            self.textes.append(["Vous avez " + str(self.vaisseau.score)\
                        + " points !",self.font,
            Color(20,255,20), Jeu.LARGEUR//2, Jeu.HAUTEUR+70, 0, -1, 2000])

            self.textes.append(["Merci d'avoir joué !",self.font,
            Color(255,30,170), Jeu.LARGEUR//2, Jeu.HAUTEUR+140, 0, -1, 2000])

            self.textes.append(["Vous allez maintenant voir l'espace être envahi par",self.font,
            Color(20,30,200), Jeu.LARGEUR//2, Jeu.HAUTEUR+260, 0, -1, 2000])

            self.textes.append(["les astéroides et les soucoupes des extraterrestres",self.font, 
            Color(20,30,200), Jeu.LARGEUR//2, Jeu.HAUTEUR+310, 0, -1, 2000])

            self.textes.append(["Plus rien ni personne ne peut les arrêter désormais",self.font,
            Color(220,220,230), Jeu.LARGEUR//2, Jeu.HAUTEUR+400, 0, -1, 2000])
            
            self.textes.append(["A part si...",self.font,
            Color(30,255,255), Jeu.LARGEUR//2, Jeu.HAUTEUR+600, 0, -1, 2000])

            self.textes.append(["Vous décidez de faire une nouvelle partie !",self.font,
            Color(225,200,20), Jeu.LARGEUR//2, Jeu.HAUTEUR+670, 0, -1, 2000])

            #faire exploser le vaisseau
            self.exploser(self.vaisseau)
            self.vaisseau.mort = True
            
            #laisser une vitesse au vaisseau pour que les soucoupes
            #qui sont sur l'écran continuent de se déplacer
            self.vaisseau.vitesse = Vector2(1.5,1.5)
            
        #metre à jour l'invincibilité du vaisseau
        if self.vaisseau.invisibilité > 0:
            self.vaisseau.invisibilité -= 1

    def _dessiner(self):
        """
        fait apparaitre tous les objets à l'écran
        """
        #effacer
        self.fenetre.blit(self.fonds_ecran, (0, 0))
        #redessiner
        for asteroide in self.asteroides:
            asteroide.dessiner(self.fenetre)
        for soucoupe in self.soucoupes:
            soucoupe.dessiner(self.fenetre)
        for missile in self.vaisseau.missiles:
            missile.dessiner(self.fenetre)
        if self.vaisseau.nb_vies > 0:
            self.vaisseau.dessiner(self.fenetre)

        #afficher les explosions
        self.afficher_les_explosions()
        #générer de nouveaux textes si besoin
        self.generer_nouveaux_textes()
        #afficher les textes temporaires
        self.afficher_textes()

        #vitesse de rafraîchissement
        self.horloge.tick(60)
        pygame.display.update()
        

if __name__ == "__main__":
    partie  = Jeu()
    partie.boucle_inf()


























