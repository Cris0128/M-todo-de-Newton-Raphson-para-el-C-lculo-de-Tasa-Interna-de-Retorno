from flask import Flask, render_template, request, jsonify # type: ignore
from werkzeug.exceptions import BadRequest
import math

app = Flask(__name__)

# Función f(i) = VPN
def calcular_vpn(i, P, CF, n):
    suma = 0
    for k in range(1, n + 1):
        suma += CF / ((1 + i) ** k)
    return -P + suma

# Derivada f'(i)
def calcular_derivada(i, P, CF, n):
    suma = 0
    for k in range(1, n + 1):
        suma += (k * CF) / ((1 + i) ** (k + 1))
    return -suma

# Método de Newton-Raphson
def newton_raphson(P, CF, n, semilla, max_iter, tolerancia):
    i_actual = semilla
    iteraciones = []
    
    for iter_actual in range(max_iter):
        f_val = calcular_vpn(i_actual, P, CF, n)
        f_prima_val = calcular_derivada(i_actual, P, CF, n)
        
        if abs(f_prima_val) < 1e-12:
            return None, iteraciones, "Derivada muy cercana a cero"
        
        i_siguiente = i_actual - f_val / f_prima_val
        error = abs(i_siguiente - i_actual)
        
        iteraciones.append({
            'iteracion': iter_actual + 1,
            'i': round(i_actual * 100, 8),
            'vpn': round(f_val, 8),
            'error': round(error, 12)
        })
        
        i_actual = i_siguiente
        
        if error < tolerancia:
            return i_actual, iteraciones, "Convergencia exitosa"
    
    return i_actual, iteraciones, "Máximo de iteraciones alcanzado"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calcular', methods=['POST'])
def calcular():
    try:
        datos = request.get_json()
        P = float(datos['inversion'])
        CF = float(datos['flujo'])
        n = int(datos['anios'])
        semilla = float(datos['semilla'])
        max_iter = int(datos['maxIter'])
        tolerancia = float(datos['tolerancia'])
        
        if P <= 0 or CF <= 0 or n <= 0:
            return jsonify({'error': 'Los valores deben ser positivos'}), 400
        
        if semilla <= -1:
            return jsonify({'error': 'La semilla debe ser > -1'}), 400
        
        raiz, iteraciones, mensaje = newton_raphson(P, CF, n, semilla, max_iter, tolerancia)
        
        if raiz is None:
            return jsonify({'error': mensaje}), 400
        return jsonify({
            'tir': round(raiz * 100, 10),
            'iteraciones': iteraciones,
            'mensaje': mensaje,
            'convergio': True
        })
    
    except (KeyError, TypeError, ValueError, BadRequest) as e:
        return jsonify({'error': str(e)}), 400
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)