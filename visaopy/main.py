import cv2
import numpy as np
import serial
import time
from flask import Flask, Response, jsonify

esp = serial.Serial('COM33', 115200, timeout=1)
time.sleep(3)

camera = cv2.VideoCapture(0)

app = Flask(__name__)

estado_atual = "0"
texto_status = "NADA DETECTADO"

def gerar_frames():
    global estado_atual, texto_status

    while True:
        ret, frame = camera.read()
        if not ret:
            break

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # 🟢 VERDE
        lower_green = np.array([40, 70, 70])
        upper_green = np.array([80, 255, 255])

        # 🔵 AZUL
        lower_blue = np.array([90, 70, 70])
        upper_blue = np.array([130, 255, 255])

        # 🟠 LARANJA
        lower_orange = np.array([10, 100, 100])
        upper_orange = np.array([25, 255, 255])

        mask_green = cv2.inRange(hsv, lower_green, upper_green)
        mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)
        mask_orange = cv2.inRange(hsv, lower_orange, upper_orange)

        green_pixels = cv2.countNonZero(mask_green)
        blue_pixels = cv2.countNonZero(mask_blue)
        orange_pixels = cv2.countNonZero(mask_orange)

        print("G:", green_pixels, "| B:", blue_pixels, "| O:", orange_pixels)

        # 🎯 PRIORIDADE
        if orange_pixels > 3000:
            estado = "O"
            texto = "LARANJA DETECTADO"

        elif blue_pixels > 3000:
            estado = "R"
            texto = "AZUL DETECTADO"

        elif green_pixels > 3000:
            estado = "G"
            texto = "VERDE DETECTADO"

        else:
            estado = "0"
            texto = "NADA DETECTADO"

        if estado != estado_atual:
            esp.write(estado.encode())
            estado_atual = estado
            texto_status = texto

        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/status')
def status():
    return jsonify({
        "estado": estado_atual,
        "texto": texto_status
    })


@app.route('/')
def index():
    return '''
    <html>
    <head>
        <title>CIBERSISTEMAS - SENAI 2026</title>

        <meta name="viewport" content="width=device-width, initial-scale=1">

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Segoe UI', sans-serif;
            }

            body {
                background: #f4f6f9;
                color: #333;
            }

            /* 🔷 HEADER */
            header {
                background: white;
                padding: 15px 30px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            }

            header img {
                height: 50px;
            }

            header h1 {
                font-size: 20px;
                font-weight: 600;
                color: #0056b3;
            }

            /* 📦 CONTAINER */
            .container {
                padding: 30px;
                display: flex;
                gap: 30px;
                flex-wrap: wrap;
                justify-content: center;
            }

            /* 🎥 VIDEO */
            .video-box {
                background: white;
                padding: 15px;
                border-radius: 12px;
                box-shadow: 0 5px 20px rgba(0,0,0,0.05);
                position: relative;
            }

            .video-box img {
                width: 700px;
                max-width: 100%;
                border-radius: 10px;
            }

            /* STATUS OVERLAY */
            .status-overlay {
                position: absolute;
                top: 20px;
                left: 20px;
                background: rgba(0, 86, 179, 0.9);
                color: white;
                padding: 8px 16px;
                border-radius: 8px;
                font-weight: 500;
                font-size: 14px;
            }

            /* 📊 PAINEL */
            .painel {
                background: white;
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 5px 20px rgba(0,0,0,0.05);
                min-width: 250px;
            }

            .painel h2 {
                margin-bottom: 20px;
                color: #0056b3;
                font-size: 18px;
            }

            .linha {
                display: flex;
                align-items: center;
                justify-content: space-between;
                margin-bottom: 15px;
            }

            .led {
                width: 18px;
                height: 18px;
                border-radius: 50%;
                background: #ccc;
            }

            /* 📱 RESPONSIVO */
            @media (max-width: 900px) {
                .container {
                    flex-direction: column;
                    align-items: center;
                }

                header {
                    flex-direction: column;
                    gap: 10px;
                    text-align: center;
                }
            }
        </style>
    </head>

    <body>

        <header>
            <img src="EspEye/static/logo.png" alt="Logo CIBERSISTEMAS">
            <h1>Sistema de Visão Computacional</h1>
        </header>

        <div class="container">

            <div class="video-box">
                <img src="/video_feed">
                <div id="statusTexto" class="status-overlay">Carregando...</div>
            </div>

            <div class="painel">
                <h2>Status dos Sensores</h2>

                <div class="linha">
                    <span>Verde</span>
                    <div id="verde" class="led"></div>
                </div>

                <div class="linha">
                    <span>Azul</span>
                    <div id="azul" class="led"></div>
                </div>

                <div class="linha">
                    <span>Laranja</span>
                    <div id="laranja" class="led"></div>
                </div>
            </div>

        </div>

        <script>
            async function atualizar() {
                const res = await fetch('/status');
                const data = await res.json();

                document.getElementById("verde").style.background = "#ccc";
                document.getElementById("azul").style.background = "#ccc";
                document.getElementById("laranja").style.background = "#ccc";

                if (data.estado === "G") {
                    verde.style.background = "green";
                }
                else if (data.estado === "R") {
                    azul.style.background = "#0056b3";
                }
                else if (data.estado === "O") {
                    laranja.style.background = "orange";
                }

                document.getElementById("statusTexto").innerText = data.texto;
            }

            setInterval(atualizar, 200);
        </script>

    </body>
    </html>
    '''


@app.route('/video_feed')
def video_feed():
    return Response(gerar_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)