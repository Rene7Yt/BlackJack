import pygame
import sys
import random

class Game:
    def __init__(self, saldo_inicial=500):
        pygame.init()
        self.pantalla = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Blackjack - Renessito Edition")
        self.reloj = pygame.time.Clock()
        
        # Fuentes
        self.fuente = pygame.font.SysFont("Arial", 22)
        self.fuente_logo = pygame.font.SysFont("Verdana", 20, bold=True)
        self.fuente_msj = pygame.font.SysFont("Arial", 24, bold=True)
        self.fuente_titulo = pygame.font.SysFont("Arial", 50, bold=True)

        # Colores para cartas
        self.negro_verdoso = (10, 30, 20)
        self.dorado = (255, 215, 0)
        self.plata = (200, 200, 200)
        self.blanco = (255, 255, 255)

        # Imagenes usadas
        try:
            self.img_mesa = pygame.image.load("mesa.jpg")
            self.img_mesa = pygame.transform.scale(self.img_mesa, (800, 600))
        except:
            self.img_mesa = pygame.Surface((800, 600)); self.img_mesa.fill((34, 139, 34))

        try:
            self.img_cara = pygame.image.load("images.jpg")
            self.img_cara = pygame.transform.scale(self.img_cara, (70, 100))
        except:
            self.img_cara = pygame.Surface((70, 100)); self.img_cara.fill((255, 255, 255))

        # Configuración y seleccion de Jugadores
        self.saldo_inicial = saldo_inicial
        self.num_jugadores = 1 
        self.fase = "MENU" # Fases: MENU, APUESTA, JUGANDO, RESULTADO
        self.mensaje = "Presiona 1 o 2 para elegir número de jugadores"
        
        self.reset_data_partida()

    def reset_data_partida(self):
        self.saldo_j1 = self.saldo_inicial
        self.saldo_j2 = self.saldo_inicial
        self.apuesta_j1 = 0
        self.apuesta_j2 = 0
        self.mano_casa = []
        self.mano_j1 = []
        self.mano_j2 = []
        self.turno_jugador = 1

    #variables y funciones para el juego para usar en las cartas
    def reset_ronda(self):
        palos = ['Corazones', 'Diamantes', 'Tréboles', 'Picas']
        valores = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        self.mazo = [f'{v} de {p}' for p in palos for v in valores]
        random.shuffle(self.mazo)
        
        self.mano_j1 = [self.mazo.pop(), self.mazo.pop()]
        self.mano_casa = [self.mazo.pop(), self.mazo.pop()]
        
        if self.num_jugadores == 2:
            self.mano_j2 = [self.mazo.pop(), self.mazo.pop()]
        
        self.fase = "JUGANDO"
        self.turno_jugador = 1
        self.mensaje = "Turno René: P (Pedir) | Q (Plantar)"

    def valor_carta(self, carta):
        v = carta.split(' ')[0]
        if v in ['J', 'Q', 'K']: return 10
        if v == 'A': return 11
        return int(v)

    def calcular_total(self, mano):
        if not mano: return 0
        total = sum(self.valor_carta(c) for c in mano)
        aces = sum(1 for c in mano if c.startswith('A'))
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total
    # Función para dibujar cartas, con opción de mostrar el reverso
    def dibujar_carta(self, carta, x, y, oculta=False):
        rect = pygame.Rect(x, y, 70, 100)
        if oculta:
            pygame.draw.rect(self.pantalla, self.negro_verdoso, rect)
            pygame.draw.rect(self.pantalla, self.plata, rect, 2)
            txt_r = self.fuente_logo.render("R", True, self.dorado)
            txt_k = self.fuente_logo.render("K", True, self.plata)
            self.pantalla.blit(txt_r, (x + 15, y + 30))
            self.pantalla.blit(txt_k, (x + 35, y + 45))
        else: #Mostrar colores en numeros
            self.pantalla.blit(self.img_cara, (x, y))
            pygame.draw.rect(self.pantalla, (0, 0, 0), rect, 1)
            val = carta.split(' ')[0]
            color = (200, 0, 0) if "Corazones" in carta or "Diamantes" in carta else (0, 0, 0)
            txt = self.fuente.render(val, True, color)
            self.pantalla.blit(txt, (x + 5, y + 5))
    
    # Función para procesar el turno de la casa
    def procesar_casa(self):
        while self.calcular_total(self.mano_casa) < 17:
            self.mano_casa.append(self.mazo.pop())
        
        t_casa = self.calcular_total(self.mano_casa)
        
        # Evaluar resultado para Jugador 1
        t1 = self.calcular_total(self.mano_j1)
        if t1 > 21: self.saldo_j1 -= self.apuesta_j1; r1 = "Pierde"
        elif t_casa > 21 or t1 > t_casa: self.saldo_j1 += self.apuesta_j1; r1 = "Gana"
        elif t1 < t_casa: self.saldo_j1 -= self.apuesta_j1; r1 = "Pierde"
        else: r1 = "Empate"

        # Evaluar resultado para Jugador 2 (si existe)
        if self.num_jugadores == 2:
            t2 = self.calcular_total(self.mano_j2)
            if t2 > 21: self.saldo_j2 -= self.apuesta_j2; r2 = "Pierde"
            elif t_casa > 21 or t2 > t_casa: self.saldo_j2 += self.apuesta_j2; r2 = "Gana"
            elif t2 < t_casa: self.saldo_j2 -= self.apuesta_j2; r2 = "Pierde"
            else: r2 = "Empate"
            self.mensaje = f"Player 1: {r1} | Player 2: {r2}. SPACE para continuar"
        else:
            self.mensaje = f"Player 1: {r1}. SPACE para continuar"
        
        self.fase = "RESULTADO"

    # Función principal del juego
    def ejecutar(self):
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                
                # Manejo de eventos según la fase del juego
                if ev.type == pygame.KEYDOWN:
                    if self.fase == "MENU":
                        if ev.key == pygame.K_1:
                            self.num_jugadores = 1
                            self.fase = "APUESTA"
                            self.mensaje = "Player 1, apuesta (1-9) y SPACE"
                        elif ev.key == pygame.K_2:
                            self.num_jugadores = 2
                            self.fase = "APUESTA"
                            self.mensaje = "Player 1, apuesta (1-9) y SPACE"

                    # Manejo de apuestas
                    elif self.fase == "APUESTA":
                        if pygame.K_1 <= ev.key <= pygame.K_9:
                            monto = (ev.key - pygame.K_0) * 10
                            if self.turno_jugador == 1: self.apuesta_j1 = monto
                            else: self.apuesta_j2 = monto
                        elif ev.key == pygame.K_SPACE:
                            if self.num_jugadores == 2 and self.turno_jugador == 1:
                                self.turno_jugador = 2
                                self.mensaje = "Player 2, apuesta (1-9) y SPACE"
                            else:
                                self.reset_ronda()

                    # Manejo de acciones durante el juego
                    elif self.fase == "JUGANDO":
                        if self.turno_jugador == 1:
                            if ev.key == pygame.K_p:
                                self.mano_j1.append(self.mazo.pop())
                                if self.calcular_total(self.mano_j1) > 21:
                                    if self.num_jugadores == 2: self.turno_jugador = 2; self.mensaje = "Turno Player 2: P | Q"
                                    else: self.procesar_casa()
                            elif ev.key == pygame.K_q:
                                if self.num_jugadores == 2: self.turno_jugador = 2; self.mensaje = "Turno Player 2: P | Q"
                                else: self.procesar_casa()
                        
                        # Acciones para el Jugador 2 (si existe)
                        elif self.turno_jugador == 2:
                            if ev.key == pygame.K_p:
                                self.mano_j2.append(self.mazo.pop())
                                if self.calcular_total(self.mano_j2) > 21: self.procesar_casa()
                            elif ev.key == pygame.K_q: self.procesar_casa()

                    # Reiniciar juego después de mostrar resultados
                    elif self.fase == "RESULTADO" and ev.key == pygame.K_SPACE:
                        self.fase = "APUESTA"
                        self.turno_jugador = 1
                        self.mensaje = "Player 1, apuesta (1-9) y SPACE"

            # Dibujo de la mesa y cartas según la fase del juego
            self.pantalla.blit(self.img_mesa, (0, 0))
            
            
            if self.fase == "MENU":
                tit = self.fuente_titulo.render("BLACKJACK", True, self.dorado)
                sub = self.fuente_msj.render("1. Un Jugador | 2. Dos Jugadores", True, self.blanco)
                self.pantalla.blit(tit, (250, 200))
                self.pantalla.blit(sub, (230, 300))
            else:
                # Dibujar Casa
                for i, c in enumerate(self.mano_casa):
                    self.dibujar_carta(c, 350 + (i*80), 50, oculta=(i==1 and self.fase=="JUGANDO"))
                
                
                if self.fase != "JUGANDO":
                    total_casa = self.calcular_total(self.mano_casa)
                    txt_casa = self.fuente.render(f"Total: {total_casa}", True, self.dorado)
                    self.pantalla.blit(txt_casa, (350, 160))

                # Dibujar cartas del Jugador 1
                for i, c in enumerate(self.mano_j1):
                    self.dibujar_carta(c, 150 + (i*80), 300)
                j1_txt = self.fuente.render(f"Player 1: ${self.saldo_j1} (Ap: {self.apuesta_j1})", True, self.blanco)
                self.pantalla.blit(j1_txt, (150, 420))

                t1 = self.calcular_total(self.mano_j1)
                txt_t1 = self.fuente.render(f"Total: {t1}", True, self.dorado)
                self.pantalla.blit(txt_t1, (150, 270))


                # Dibujar cartas del Jugador 2 (Si existe)
                if self.num_jugadores == 2:
                    for i, c in enumerate(self.mano_j2):
                        self.dibujar_carta(c, 500 + (i*80), 300)
                    j2_txt = self.fuente.render(f"Player 2: ${self.saldo_j2} (Ap: {self.apuesta_j2})", True, self.blanco)
                    self.pantalla.blit(j2_txt, (500, 420))

                    t2 = self.calcular_total(self.mano_j2)
                    txt_t2 = self.fuente.render(f"Total: {t2}", True, self.dorado)
                    self.pantalla.blit(txt_t2, (500, 270))

                # Mensaje de estado
                msg = self.fuente_msj.render(self.mensaje, True, self.dorado)
                self.pantalla.blit(msg, (50, 530))

            # Actualizar pantalla y controlar FPS
            pygame.display.flip()
            self.reloj.tick(60)

# Punto de entrada del programa
if __name__ == "__main__":
    Game(saldo_inicial=100).ejecutar()