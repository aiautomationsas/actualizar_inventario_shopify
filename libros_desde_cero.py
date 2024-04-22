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
df = df[(df['PRECIO'] > 5000) & (df['INVENTARIO'] > 1) & (df['FI_CODIGO'].between(9780000000000, 9789999999999))]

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


df['Handle'] = df.apply(lambda row: 'libro-' + limpiar_texto_url(row['NOMBRE_LIBRO']) + '-' + limpiar_texto_url(row['AUTOR']) + '-' + str(row['ISBN']), axis=1)
df['Title'] = "LIBRO " + df['NOMBRE_LIBRO']
df['Body (HTML)'] = '<meta charset="utf-8"> <h2>LIBRO ' + df['NOMBRE_LIBRO'] + '</h2> <h2>Autor: ' + df['AUTOR'] + '</h2> <h3>Ficha técnica</h3> <strong>Editorial: </strong> ' + df['EDITORIAL'] + ' <strong>ISBN: </strong> ' + df['ISBN'].astype(str)
df['Vendor'] = df['EDITORIAL']
df['Type'] = df['CATEGORIA']
df['Tags'] = df['NOMBRE_LIBRO'] + ', ' + df['EDITORIAL'] + ', ' + df['AUTOR'] + ', ' + df['CATEGORIA']
df['Published'] = True
df['Option1 Name'] = "Title"
df['Option1 Value'] = "Default Title" 
df['Option2 Name'] = ""
df['Option2 Value'] = ""
df['Option3 Name'] = ""
df['Option3 Value'] = ""
df['Variant SKU'] = ""
df['Variant Grams'] = 0
df['Variant Inventory Tracker'] = "shopify"
df['Variant Inventory Qty'] = df['INVENTARIO']
df['Variant Inventory Policy'] = "deny"
df['Variant Fulfillment Service'] = "manual"
df['Variant Price'] = df['PVP']
df['Variant Compare At Price'] = ""
df['Variant Requires Shipping'] = True
df['Variant Taxable'] = False
df['Variant Barcode'] = df['ISBN']
df['Image Src'] = "http://pictures.abebooks.com/isbn/" + df['ISBN'].astype(str) + "-us-300.jpg"
df['Image Position'] = 1
df['Image Alt Text'] = "Libro " + df['NOMBRE_LIBRO'] + " de " + df['AUTOR']
df['Gift Card'] = False
df['SEO Title'] = "Libro " + df['NOMBRE_LIBRO'] + " de " + df['AUTOR']
df['SEO Description'] = 'Compra el libro ' + df['NOMBRE_LIBRO'] + ' de ' + df['AUTOR'] + ', ISBN: ' + df['ISBN'].astype(str) + '. Editorial ' + df['EDITORIAL']
df['Status'] = "active"

# Lista de columnas a eliminar
columnas_a_eliminar = ['ISBN', 'AÑO', 'NOMBRE_LIBRO', 'EDITORIAL', 'CATEGORIA', 'AUTOR', 'PVP', 'INVENTARIO']

# Eliminar las columnas especificadas
df_sin_columnas = df.drop(columns=columnas_a_eliminar)

# Ahora df_sin_columnas no contiene las columnas especificadas
# Puedes proceder a exportar df_sin_columnas a un archivo CSV
df_sin_columnas.to_csv('df_libros_nuevos.csv', index=False)