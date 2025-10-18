"""Configuration settings for the application."""

# File paths
EXCEL_FILE = "INFORMEWEB.xlsx"
SHOPIFY_EXPORT_FILE = "products_export_1.csv"
ISBN_NO_IMAGE_FILE = "ISBN-sin-imagen.csv"

# Output files
OUTPUT_PRODUCTS = "hoja_producto_xlsx.csv"
OUTPUT_SHOPIFY_CLEANED = "shopify_products_export_cleaned.csv"
OUTPUT_NEW_BOOKS = "df_libros_nuevos.csv"
OUTPUT_PRICE_UPDATE = "df_actualizar_precio.csv"
OUTPUT_INVENTORY_UPDATE = "df_actualizar_inventario.csv"

# Product filtering criteria
MIN_PRICE = 5000
MIN_INVENTORY = 1
ISBN_RANGE = (97800000000, 9789999999999)

# Column mappings
COLUMN_MAPPING = {
    'FI_CODIGO': 'ISBN',
    'FI_MODELO': 'CATEGORIA',
    'FI_DESCRIPCION': 'NOMBRE_LIBRO',
    'FI_SUBCATEGORIA': 'AUTOR',
    'EDITORIAL': 'EDITORIAL',
    'CANTIDAD': 'INVENTARIO',
    'PRECIO': 'PVP',
}

# Columns to drop
COLUMNS_TO_DROP = [
    'INICIO', 'FI_CATEGORIA', 'CANTIDAD', 'FIRME',
    'FI_REFERENCIA', 'CONSIGNACION'
] 