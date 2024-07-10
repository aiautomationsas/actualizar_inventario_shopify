import csv
import re

# Ruta del archivo de texto
ruta_archivo_texto = 'libros_sin_imagenes.txt'
# Ruta del archivo CSV
ruta_archivo_csv = 'ISBN-sin-imagen.csv'

# Expresión regular para encontrar el ISBN en las URLs
regex = r'/isbn/([0-9]+)-us'

# Lista para almacenar los ISBNs encontrados
isbns = []
# Leer el archivo de texto y buscar ISBNs
with open(ruta_archivo_texto, 'r', encoding='utf-8') as archivo:
    contenido = archivo.read()
    isbns_encontrados = re.findall(regex, contenido)
    isbns.extend(isbns_encontrados)

# Leer el archivo CSV existente y obtener el último ISBN
ultimo_isbn = None
with open(ruta_archivo_csv, 'r', encoding='utf-8', newline='') as archivo_csv:
    reader = csv.reader(archivo_csv)
    for row in reader:
        ultimo_isbn = row[0] # Asumiendo que el ISBN está en la primera columna

# Filtrar los ISBNs para incluir solo aquellos que no están en el archivo CSV
isbns_nuevos = [isbn for isbn in isbns if isbn != ultimo_isbn]

# Leer el archivo CSV, agregar los nuevos ISBNs y escribir el contenido actualizado
with open(ruta_archivo_csv, 'r', encoding='utf-8', newline='') as archivo_csv:
    contenido_csv = archivo_csv.read()

# Asegurarse de que el contenido termine con un salto de línea
if not contenido_csv.endswith('\n'):
    contenido_csv += '\n'

# Agregar los nuevos ISBNs al contenido del archivo CSV
for isbn in isbns_nuevos:
    contenido_csv += isbn + '\n'

# Escribir el contenido actualizado de nuevo al archivo CSV
with open(ruta_archivo_csv, 'w', encoding='utf-8', newline='') as archivo_csv:
    archivo_csv.write(contenido_csv)

print("Archivo CSV actualizado con éxito.")