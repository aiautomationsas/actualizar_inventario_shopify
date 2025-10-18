import pandas as pd
import numpy as np
from unidecode import unidecode
import warnings
import re


# Suppress the FutureWarning
warnings.filterwarnings("ignore", category=FutureWarning)

#Clean text to be used like url
def limpiar_texto_url(texto):
    # Convertir caracteres Unicode a ASCII
    texto = unidecode(texto)
    # Reemplazar caracteres especiales
    texto = re.sub(r'[^\w\s-]', '', texto)
    # Reemplazar espacios por guiones
    texto = texto.replace(" ", "-")
    # Convertir a minúsculas
    texto = texto.lower()
    return texto

def clean_ascii_characters(value):
    """Clean non-ASCII characters from a string."""
    return ''.join(i if ord(i) < 128 else '' for i in unidecode(str(value)))

def clean_and_convert_to_int(df, column_name):
    """Clean non-numeric characters and convert the column to integers."""
    df[column_name] = df[column_name].str.replace(r'[^0-9]', '', regex=True)
    df[column_name] = pd.to_numeric(df[column_name], errors='coerce').fillna(0).astype(np.int64)
    return df

def clean_characters(df):
    """Clean non-ASCII characters and convert specific columns to integers."""
    df = df.applymap(clean_ascii_characters)
    df = clean_and_convert_to_int(df, 'FI_CODIGO')
    df = clean_and_convert_to_int(df, 'PRECIO')
    return df

def prepare_products_export(file_path):
    """Prepare product export data."""
    df_productos = pd.read_csv(file_path)
    df_productos['ISBN'] = df_productos['Variant Barcode'].str.replace("'", "").replace('', np.nan).fillna(0).astype(np.int64)
    return df_productos.loc[:, ['Handle', 'Title', 'Option1 Name', 'Option1 Value', 'Option2 Name', 'Option2 Value', 'Option3 Name', 'Option3 Value', 'ISBN', 'Tags', 'Variant Price']]

# Load Excel file and create a dataframe
df = pd.read_excel("INFORMEWEB.xlsx", "PRODUCTOS")

# Clean characters and convert to integers
df = clean_characters(df)

# Select the maximum value between Firme and consignación
df['INVENTARIO'] = df[['FIRME', 'CONSIGNACION']].max(axis=1)
df = clean_and_convert_to_int(df, 'INVENTARIO')

# Filter
df = df[(df['PRECIO'] > 5000) & (df['INVENTARIO'] > 1) & (df['FI_CODIGO'].between(97800000000, 9789999999999))]
# Divide the 'PRECIO' column by 100
# This will truncate the decimal part after division
df['PRECIO'] = (df['PRECIO'] / 100).astype(int)

# Rename the columns as specified
column_mapping = {
    'FI_CODIGO': 'ISBN',
    'FI_MODELO': 'CATEGORIA',
    'FI_DESCRIPCION': 'NOMBRE_LIBRO',
    'FI_SUBCATEGORIA': 'AUTOR',
    'EDITORIAL': 'EDITORIAL',
    'CANTIDAD': 'INVENTARIO',
    'PRECIO': 'PVP',
}
df.rename(columns=column_mapping, inplace=True)

# Insertar la columna 'AÑO' en la posición 2 y llenarla con NaN
df.insert(2, 'AÑO', np.nan)

# 'inicio' is a column name to be removed
# Check if the columns exist before trying to drop them to avoid KeyError

if 'INICIO' in df.columns:
   df.drop(columns=['INICIO'], inplace=True)

if 'FI_CATEGORIA' in df.columns:
   df.drop(columns=['FI_CATEGORIA'], inplace=True)

if 'CANTIDAD' in df.columns:
   df.drop(columns=['CANTIDAD'], inplace=True)

if 'FIRME' in df.columns:
   df.drop(columns=['FIRME'], inplace=True)
   
if 'FI_REFERENCIA' in df.columns:
   df.drop(columns=['FI_REFERENCIA'], inplace=True)
   
if 'CONSIGNACION' in df.columns:
   df.drop(columns=['CONSIGNACION'], inplace=True)

df = df.dropna(subset=['AUTOR'])


# Save to CSV
df.to_csv('hoja_producto_xlsx.csv', index=False)

"""################################ SHOPFY PRODUCTS EXPORT CLEANED  1 SOLO ARCHIVO EXPORTED CSV     #######################################"""

# #######Open files and prepare them
df_products_export_1 = prepare_products_export("products_export_1.csv")
#df_products_export_2 = prepare_products_export("products_export_2.csv")

########Concatenate product exports
#df_products_shopify = pd.concat([df_products_export_1, df_products_export_2])
##### Truncate 'Variant Price' and convert to integer
# Before converting 'Variant Price' to integer, fill NaN values with a default value, e.g., 0
df_products_export_1['Variant Price'] = df_products_export_1['Variant Price'].fillna(0)

# Now it is safe to convert 'Variant Price' to integer since NaN values have been handled
df_products_export_1['Variant Price'] = df_products_export_1['Variant Price'].astype(int)

# Define una expresión regular más general para caracteres no deseados
# Esta expresión regular intenta capturar una amplia gama de caracteres no deseados
pattern = re.compile(r'[^\x00-\x7F]+')

# Encuentra las filas que contienen los caracteres no deseados en el campo "Title"
rows_to_drop = df_products_export_1[df_products_export_1['Title'].str.contains(pattern, na=False)].index

# Elimina esas filas del DataFrame
df_products_export_1.drop(rows_to_drop, inplace=True)

df_products_shopify = df_products_export_1.copy(deep=True)

# Ahora puedes guardar el DataFrame modificado en un archivo CSV
df_products_shopify.to_csv('shopify_products_export_cleaned.csv', index=False)

"""################################ SHOPFY PRODUCTS EXPORT CLEANED       #######################################"""
"""
# Open files and prepare them
df_products_export_1 = prepare_products_export("products_export_1.csv")
df_products_export_2 = prepare_products_export("products_export_2.csv")

# Concatenate product exports
df_products_shopify = pd.concat([df_products_export_1, df_products_export_2])
# Truncate 'Variant Price' and convert to integer
# Before converting 'Variant Price' to integer, fill NaN values with a default value, e.g., 0
df_products_shopify['Variant Price'] = df_products_shopify['Variant Price'].fillna(0)

# Now it is safe to convert 'Variant Price' to integer since NaN values have been handled
df_products_shopify['Variant Price'] = df_products_shopify['Variant Price'].astype(int)

# Define una expresión regular más general para caracteres no deseados
# Esta expresión regular intenta capturar una amplia gama de caracteres no deseados
pattern = re.compile(r'[^\x00-\x7F]+')

# Encuentra las filas que contienen los caracteres no deseados en el campo "Title"
rows_to_drop = df_products_shopify[df_products_shopify['Title'].str.contains(pattern, na=False)].index

# Elimina esas filas del DataFrame
df_products_shopify.drop(rows_to_drop, inplace=True)



# Ahora puedes guardar el DataFrame modificado en un archivo CSV
df_products_shopify.to_csv('shopify_products_export_cleaned.csv', index=False)
"""

"""#######################################      LIBROS NUEVOS  #######################################  """

# Perform an anti-join to find books in df not in df_products_shopify
df_libros_nuevos = pd.merge(df, df_products_shopify, on='ISBN', how='left', indicator=True)
df_libros_nuevos = df_libros_nuevos[df_libros_nuevos['_merge'] == 'left_only'].drop(columns=['_merge'])

# Optional: Drop additional columns from df_products_shopify added during the merge
df_libros_nuevos = df_libros_nuevos[df.columns]

# #########Excluir del dataframe df_libros_nuevos los registros de un dataset creado a partir del archivo ISBN-sin_imagen.csv##########

# Cargar el dataset ISBN-sin_imagen.csv en un DataFrame
df_isbn_sin_imagen = pd.read_csv('ISBN-sin-imagen.csv')

# Realizar una operación de "anti-join" para excluir los registros que coinciden en la columna ISBN
df_libros_nuevos = df_libros_nuevos.merge(df_isbn_sin_imagen[['ISBN']], on='ISBN', how='left', indicator=True)
df_libros_nuevos = df_libros_nuevos[df_libros_nuevos['_merge'] == 'left_only'].drop(columns=['_merge'])



# Crear la columna 'Handle' combinando NOMBRE_LIBRO, AUTOR, e ISBN
# y aplicando la función limpiar_texto para formar la URL
df_libros_nuevos['Handle'] = df_libros_nuevos.apply(lambda row: 'libro-' + limpiar_texto_url(row['NOMBRE_LIBRO']) + '-' + limpiar_texto_url(row['AUTOR']) + '-' + str(row['ISBN']), axis=1)
df_libros_nuevos['Title'] = "LIBRO " + df_libros_nuevos['NOMBRE_LIBRO']
df_libros_nuevos['Body (HTML)'] = '<meta charset="utf-8"> <h2>LIBRO ' + df_libros_nuevos['NOMBRE_LIBRO'] + '</h2> <h2>Autor: ' + df_libros_nuevos['AUTOR'] + '</h2> <h3>Ficha técnica</h3> <strong>Editorial: </strong> ' + df_libros_nuevos['EDITORIAL'] + ' <strong>ISBN: </strong> ' + df_libros_nuevos['ISBN'].astype(str)
df_libros_nuevos['Vendor'] = df_libros_nuevos['EDITORIAL']
df_libros_nuevos['Type'] = df_libros_nuevos['CATEGORIA']
df_libros_nuevos['Tags'] = df_libros_nuevos['NOMBRE_LIBRO'] + ', ' + df_libros_nuevos['EDITORIAL'] + ', ' + df_libros_nuevos['AUTOR'] + ', ' + df_libros_nuevos['CATEGORIA']
df_libros_nuevos['Published'] = True
df_libros_nuevos['Option1 Name'] = "Title"
df_libros_nuevos['Option1 Value'] = "Default Title"
df_libros_nuevos['Option2 Name'] = ""
df_libros_nuevos['Option2 Value'] = ""
df_libros_nuevos['Option3 Name'] = ""
df_libros_nuevos['Option3 Value'] = ""
df_libros_nuevos['Variant SKU'] = ""
df_libros_nuevos['Variant Grams'] = 0
df_libros_nuevos['Variant Inventory Tracker'] = "shopify"
df_libros_nuevos['Variant Inventory Qty'] = df_libros_nuevos['INVENTARIO']
df_libros_nuevos['Variant Inventory Policy'] = "deny"
df_libros_nuevos['Variant Fulfillment Service'] = "manual"
df_libros_nuevos['Variant Price'] = df_libros_nuevos['PVP']
df_libros_nuevos['Variant Compare At Price'] = ""
df_libros_nuevos['Variant Requires Shipping'] = True
df_libros_nuevos['Variant Taxable'] = False
df_libros_nuevos['Variant Barcode'] = df_libros_nuevos['ISBN']
df_libros_nuevos['Image Src'] = "http://pictures.abebooks.com/isbn/" + df_libros_nuevos['ISBN'].astype(str) + "-us-300.jpg"
df_libros_nuevos['Image Position'] = 1
df_libros_nuevos['Image Alt Text'] = "Libro " + df_libros_nuevos['NOMBRE_LIBRO'] + " de " + df_libros_nuevos['AUTOR']
df_libros_nuevos['Gift Card'] = False
df_libros_nuevos['SEO Title'] = "Libro " + df_libros_nuevos['NOMBRE_LIBRO'] + " de " + df_libros_nuevos['AUTOR']
df_libros_nuevos['SEO Description'] = 'Compra el libro ' + df_libros_nuevos['NOMBRE_LIBRO'] + ' de ' + df_libros_nuevos['AUTOR'] + ', ISBN: ' + df_libros_nuevos['ISBN'].astype(str) + '. Editorial ' + df_libros_nuevos['EDITORIAL']
df_libros_nuevos['Status'] = "active"

# Lista de columnas a eliminar
columnas_a_eliminar = ['ISBN', 'AÑO', 'NOMBRE_LIBRO', 'EDITORIAL', 'CATEGORIA', 'AUTOR', 'PVP', 'INVENTARIO']

# Eliminar las columnas especificadas
df_libros_nuevos_sin_columnas = df_libros_nuevos.drop(columns=columnas_a_eliminar)

# Ahora df_libros_nuevos_sin_columnas no contiene las columnas especificadas
# Puedes proceder a exportar df_libros_nuevos_sin_columnas a un archivo CSV
df_libros_nuevos_sin_columnas.to_csv('df_libros_nuevos.csv', index=False)


"""################################### ACTUALIZAR PRECIOS ##########################################"""

# Crear un dataframe df_actualizar_precio a partir de df_products_shopify
columns_to_keep = [
    'Handle', 'Title',
    'Option1 Name', 'Option1 Value',
    'Option2 Name', 'Option2 Value',
    'Option3 Name', 'Option3 Value',
    'ISBN'  # Mantenemos ISBN temporalmente para el cálculo
]

df_actualizar_precio = df_products_shopify[columns_to_keep].copy()

# Modificar la columna 'Variant Price'
df_actualizar_precio['Variant Price'] = df_actualizar_precio['ISBN'].apply(
    lambda x: df.loc[df['ISBN'] == x, 'PVP'].values[0] if x in df['ISBN'].values else 0
)

# Filtrar los 'Variant Price' mayores a 5000
df_actualizar_precio = df_actualizar_precio[df_actualizar_precio['Variant Price'] > 5000]

# Eliminar la columna ISBN que ya no necesitamos
df_actualizar_precio = df_actualizar_precio.drop('ISBN', axis=1)

# Guardar el archivo CSV con las columnas específicas
df_actualizar_precio.to_csv('df_actualizar_precio.csv', index=False)

"""################################ ACTUALIZAR INVENTARIO ########################################"""


# Función para buscar el ISBN y devolver el valor de INVENTARIO o 0 si no existe
def buscar_inventario(isbn):
    inventario = df.loc[df['ISBN'] == isbn, 'INVENTARIO'].values
    return inventario[0] if inventario.size > 0 else 0

# Crear el DataFrame df_actualizar_inventario
df_actualizar_inventario = df_products_shopify[['Handle', 'Title', 'Option1 Name', 'Option1 Value', 'ISBN']].copy()

# Agregar las columnas vacías
df_actualizar_inventario['Option2 Name'] = ''
df_actualizar_inventario['Option2 Value'] = ''
df_actualizar_inventario['Option3 Name'] = ''
df_actualizar_inventario['Option3 Value'] = ''
df_actualizar_inventario['SKU'] = ''
df_actualizar_inventario['HS Code'] = ''
df_actualizar_inventario['COO'] = ''

# Agregar las columnas con valores específicos
df_actualizar_inventario['Location'] = 'Estadio'
df_actualizar_inventario['Incoming'] = 0
df_actualizar_inventario['Unavailable'] = 0
df_actualizar_inventario['Committed'] = 0

# Agregar la columna 'Available' usando la función buscar_inventario
df_actualizar_inventario['Available'] = df_actualizar_inventario['ISBN'].apply(buscar_inventario)

# Copiar los valores de 'Available' a 'On hand'
df_actualizar_inventario['On hand'] = df_actualizar_inventario['Available']

# Ahora df_actualizar_inventario está listo y puedes guardarlo en un archivo CSV si lo deseas
df_actualizar_inventario.to_csv('df_actualizar_inventario.csv', index=False)
