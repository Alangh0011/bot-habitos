# Usamos una imagen oficial de Python ligera y segura
FROM python:3.11-slim

# Establecemos el directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos el archivo de dependencias primero (Buena práctica para aprovechar la caché de Docker)
COPY requirements.txt .

# Instalamos las dependencias sin guardar caché temporal para mantener la imagen ligera
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos todo el código fuente al contenedor
COPY . .

# Comando maestro para mantener el bot corriendo
CMD ["python", "main.py"]