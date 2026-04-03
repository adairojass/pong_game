# Pong Game (Pygame)

Juego Pong 2D desarrollado en Python con estructura modular, modo 1v1 y modo CPU, estados de juego y menu visual moderno.

## Caracteristicas

- Resolucion base 800x600
- 60 FPS
- Modo dos jugadores
- Modo contra CPU con dificultad ajustable
- Estados: inicio, jugando, pausa, fin
- Rebote dinamico con incremento progresivo de velocidad
- Sonidos para impacto y anotacion
- Pantalla completa con F11 o Alt+Enter

## Requisitos

- Python 3.10 o superior
- pip
- pygame

## Instalacion recomendada (macOS/Linux)

Desde la carpeta del proyecto:

```bash
cd ~/Desktop/pong_game
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install pygame
```

## Instalacion recomendada (Windows PowerShell)

Desde la carpeta del proyecto:

```powershell
cd $HOME\Desktop\pong_game
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install pygame
```

## Comando para correr el proyecto

Con el entorno virtual activado:

```bash
python main.py
```

En una sola linea (macOS/Linux, sin activar manualmente):

```bash
~/Desktop/pong_game/.venv/bin/python ~/Desktop/pong_game/main.py
```

## Dependencias por archivo

- Python: ver [requirements.txt](requirements.txt)
- Dependencia principal: pygame

## Controles

- Jugador 1: W / S
- Jugador 2: Flechas arriba/abajo
- Inicio: 1 (dos jugadores) o 2 (vs CPU)
- Pausa: P
- Pantalla completa: F11 o Alt+Enter
- Reiniciar (pantalla final): R o clic en boton
- Volver al menu: ESC
- Dificultad CPU: [ y ]

## Estructura

- main.py
- config.py
- game.py
- input_handler.py
- paddle.py
- ball.py
- score.py
- assets/sounds
- assets/images

## Documentacion del repositorio

- Guia de contribucion: [CONTRIBUTING.md](CONTRIBUTING.md)
- Licencia: [LICENSE](LICENSE)
