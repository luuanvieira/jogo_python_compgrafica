# jogo_quimica_geometria.py

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math

# ========================
# Gerar círculo (vértices)
# ========================
def gerar_circulo(raio=0.1, pontos=30):
    vertices = []
    for i in range(pontos):
        ang = 2 * math.pi * i / pontos
        vertices.append((raio * math.cos(ang), raio * math.sin(ang)))
    return vertices

# ========================
# Classe objeto
# ========================
class Objeto:
    def __init__(self, cor, simbolo, tx=0, ty=0):
        self.vertices = gerar_circulo()
        self.cor = cor
        self.simbolo = simbolo
        self.tx = tx
        self.ty = ty
        self.angulo = 0
        self.escala = 1
        self.fixo = False

    def desenhar(self):
        glPushMatrix()

        # Transformações (SRO)
        glTranslatef(self.tx, self.ty, 0)
        glRotatef(self.angulo, 0, 0, 1)
        glScalef(self.escala, self.escala, 1)

        glColor3f(*self.cor)

        glBegin(GL_POLYGON)
        for v in self.vertices:
            glVertex2f(v[0], v[1])
        glEnd()

        # símbolo
        glColor3f(1,1,1)
        glRasterPos2f(-0.03, -0.02)
        for c in self.simbolo:
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))

        glPopMatrix()

# ========================
# Fases (com geometria)
# ========================
fases = [
    {
        "nome": "H2O",
        "geometria": "Angular",
        "dados": [
            ("O",(1,0,0), 0,0),
            ("H",(1,1,0), -0.7,0.5),
            ("H",(1,1,0), 0.7,-0.5)
        ],
        "pos": [None, (-0.2,-0.2), (0.2,-0.2)]
    },

    {
        "nome": "CO2",
        "geometria": "Linear",
        "dados": [
            ("C",(0,1,0), 0,0),
            ("O",(1,0,0), -0.7,0),
            ("O",(1,0,0), 0.7,0)
        ],
        "pos": [None, (-0.3,0), (0.3,0)]
    },

    {
        "nome": "NH3",
        "geometria": "Piramidal",
        "dados": [
            ("N",(0,0,1), 0,0),
            ("H",(1,1,0), -0.7,0.5),
            ("H",(1,1,0), 0.7,0.5),
            ("H",(1,1,0), 0,-0.7)
        ],
        "pos": [None, (-0.2,0.2), (0.2,0.2), (0,-0.3)]
    }
]

fase_atual = 0
objetos = []
posicoes = []
mensagem = ""
geometria_atual = ""
obj_sel = 0

# ========================
# Carregar fase
# ========================
def carregar():
    global objetos, posicoes, mensagem, geometria_atual

    objetos.clear()
    dados = fases[fase_atual]

    for s, c, x, y in dados["dados"]:
        objetos.append(Objeto(c, s, x, y))

    posicoes[:] = dados["pos"]
    mensagem = "Monte: " + dados["nome"]
    geometria_atual = dados["geometria"]

# ========================
# Distância
# ========================
def dist(a,b):
    return math.sqrt((a.tx-b.tx)**2 + (a.ty-b.ty)**2)

# ========================
# Verificação
# ========================
def verificar():
    global mensagem

    completo = True

    for i in range(1, len(objetos)):
        if not objetos[i].fixo:
            if dist(objetos[0], objetos[i]) < 0.25:
                objetos[i].tx, objetos[i].ty = posicoes[i]
                objetos[i].fixo = True
            else:
                completo = False

    if completo:
        mensagem = f"{fases[fase_atual]['nome']} formada - Geometria {geometria_atual}"
        glutTimerFunc(2000, proxima, 0)

# ========================
# Próxima fase
# ========================
def proxima(v):
    global fase_atual
    fase_atual = (fase_atual + 1) % len(fases)
    carregar()
    glutPostRedisplay()

# ========================
# Ligações
# ========================
def ligacoes():
    glColor3f(1,1,1)
    glLineWidth(2)

    glBegin(GL_LINES)
    for i in range(1, len(objetos)):
        if objetos[i].fixo:
            glVertex2f(objetos[0].tx, objetos[0].ty)
            glVertex2f(objetos[i].tx, objetos[i].ty)
    glEnd()

# ========================
# Texto
# ========================
def texto(x,y,msg):
    glRasterPos2f(x,y)
    for c in msg:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))

# ========================
# Display
# ========================
def display():
    glClear(GL_COLOR_BUFFER_BIT)

    ligacoes()

    for o in objetos:
        o.desenhar()

    glColor3f(1,1,1)
    texto(-0.9,0.85,mensagem)
    texto(-0.9,0.75,"1..n seleciona")
    texto(-0.9,0.65,"WASD move | Q/E gira | Z/X escala")

    glutSwapBuffers()

# ========================
# Teclado
# ========================
def teclado(tecla,x,y):
    global obj_sel

    tecla = tecla.decode("utf-8")

    if tecla.isdigit():
        i = int(tecla)-1
        if i < len(objetos):
            obj_sel = i

    obj = objetos[obj_sel]

    if obj.fixo:
        return

    if tecla == 'w': obj.ty += 0.05
    elif tecla == 's': obj.ty -= 0.05
    elif tecla == 'a': obj.tx -= 0.05
    elif tecla == 'd': obj.tx += 0.05

    elif tecla == 'q': obj.angulo += 5
    elif tecla == 'e': obj.angulo -= 5

    elif tecla == 'z': obj.escala += 0.1
    elif tecla == 'x': obj.escala -= 0.1

    elif tecla == chr(27):
        exit()

    verificar()
    glutPostRedisplay()

# ========================
# Init
# ========================
def init():
    glClearColor(0.1,0.1,0.1,1)
    glMatrixMode(GL_PROJECTION)
    gluOrtho2D(-1,1,-1,1)

# ========================
# Main
# ========================
glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(800,600)
glutCreateWindow(b"Jogo Quimica - Geometria Molecular")

init()
carregar()
glutDisplayFunc(display)
glutKeyboardFunc(teclado)

glutMainLoop()