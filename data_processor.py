from typing import List, Dict
import pandas as pd
import numpy as np
from utils import clean_characters, clean_and_convert_to_int, limpiar_texto_url

class DataProcessor:
    def __init__(self, excel_path: str):
        """Initialize the DataProcessor with the path to the Excel file.
        
        Args:
            excel_path: Path to the Excel file containing product data
        """
        self.df = pd.read_excel(excel_path, "PRODUCTOS")
        self.df = clean_characters(self.df)
        
    def process_inventory(self) -> None:
        """Process inventory data by selecting max between FIRME and CONSIGNACION."""
        self.df['INVENTARIO'] = self.df[['FIRME', 'CONSIGNACION']].max(axis=1)
        self.df = clean_and_convert_to_int(self.df, 'INVENTARIO')
        
    def filter_products(self) -> None:
        """Filter products based on price, inventory and ISBN range."""
        self.df = self.df[
            (self.df['PRECIO'] > 5000) & 
            (self.df['INVENTARIO'] > 1) & 
            (self.df['FI_CODIGO'].between(97800000000, 9789999999999))
        ]
        self.df['PRECIO'] = (self.df['PRECIO'] / 100).astype(int)
        
    def rename_columns(self) -> None:
        """Rename columns according to the specified mapping."""
        column_mapping = {
            'FI_CODIGO': 'ISBN',
            'FI_MODELO': 'CATEGORIA',
            'FI_DESCRIPCION': 'NOMBRE_LIBRO',
            'FI_SUBCATEGORIA': 'AUTOR',
            'EDITORIAL': 'EDITORIAL',
            'CANTIDAD': 'INVENTARIO',
            'PRECIO': 'PVP',
        }
        self.df.rename(columns=column_mapping, inplace=True)
        
    def add_year_column(self) -> None:
        """Add empty AÑO column."""
        self.df.insert(2, 'AÑO', np.nan)
        
    def drop_unnecessary_columns(self) -> None:
        """Drop unnecessary columns from the DataFrame."""
        columns_to_drop = ['INICIO', 'FI_CATEGORIA', 'CANTIDAD', 'FIRME', 
                          'FI_REFERENCIA', 'CONSIGNACION']
        for col in columns_to_drop:
            if col in self.df.columns:
                self.df.drop(columns=[col], inplace=True)
                
    def clean_author_data(self) -> None:
        """Remove rows with missing author data."""
        self.df = self.df.dropna(subset=['AUTOR'])
        
    def prepare_shopify_export(self, export_file: str) -> pd.DataFrame:
        """Prepare product data for Shopify export.
        
        Args:
            export_file: Path to the Shopify export CSV file
            
        Returns:
            DataFrame prepared for Shopify export
        """
        df_products = pd.read_csv(export_file)
        df_products['ISBN'] = df_products['Variant Barcode'].str.replace("'", "").replace('', np.nan).fillna(0).astype(np.int64)
        return df_products.loc[:, ['Handle', 'Title', 'Option1 Name', 'Option1 Value', 
                                 'Option2 Name', 'Option2 Value', 'Option3 Name', 
                                 'Option3 Value', 'ISBN', 'Tags', 'Variant Price']]
        
    def create_new_books_df(self, shopify_df: pd.DataFrame, isbn_no_image_file: str) -> pd.DataFrame:
        """Create DataFrame for new books not in Shopify.
        
        Args:
            shopify_df: DataFrame with Shopify products
            isbn_no_image_file: Path to CSV with ISBNs without images
            
        Returns:
            DataFrame with new books data
        """
        # Find new books
        df_libros_nuevos = pd.merge(self.df, shopify_df, on='ISBN', how='left', indicator=True)
        df_libros_nuevos = df_libros_nuevos[df_libros_nuevos['_merge'] == 'left_only'].drop(columns=['_merge'])
        df_libros_nuevos = df_libros_nuevos[self.df.columns]
        
        # Exclude books without images
        df_isbn_sin_imagen = pd.read_csv(isbn_no_image_file)
        df_libros_nuevos = df_libros_nuevos.merge(
            df_isbn_sin_imagen[['ISBN']], 
            on='ISBN', 
            how='left', 
            indicator=True
        )
        df_libros_nuevos = df_libros_nuevos[df_libros_nuevos['_merge'] == 'left_only'].drop(columns=['_merge'])
        
        return df_libros_nuevos
        
    def create_shopify_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create Shopify-specific columns for the DataFrame.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with Shopify columns
        """
        df['Handle'] = df.apply(
            lambda row: 'libro-' + limpiar_texto_url(row['NOMBRE_LIBRO']) + '-' + 
                       limpiar_texto_url(row['AUTOR']) + '-' + str(row['ISBN']), 
            axis=1
        )
        df['Title'] = "LIBRO " + df['NOMBRE_LIBRO']
        df['Body (HTML)'] = df.apply(
            lambda row: f'<meta charset="utf-8"> <h2>LIBRO {row["NOMBRE_LIBRO"]}</h2> '
                       f'<h2>Autor: {row["AUTOR"]}</h2> <h3>Ficha técnica</h3> '
                       f'<strong>Editorial: </strong> {row["EDITORIAL"]} '
                       f'<strong>ISBN: </strong> {row["ISBN"]}',
            axis=1
        )
        df['Vendor'] = df['EDITORIAL']
        df['Type'] = df['CATEGORIA']
        df['Tags'] = df.apply(
            lambda row: f'{row["NOMBRE_LIBRO"]}, {row["EDITORIAL"]}, {row["AUTOR"]}, {row["CATEGORIA"]}',
            axis=1
        )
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
        df['Image Alt Text'] = df.apply(
            lambda row: f"Libro {row['NOMBRE_LIBRO']} de {row['AUTOR']}",
            axis=1
        )
        df['Gift Card'] = False
        df['SEO Title'] = df.apply(
            lambda row: f"Libro {row['NOMBRE_LIBRO']} de {row['AUTOR']}",
            axis=1
        )
        df['SEO Description'] = df.apply(
            lambda row: f'Compra el libro {row["NOMBRE_LIBRO"]} de {row["AUTOR"]}, '
                       f'ISBN: {row["ISBN"]}. Editorial {row["EDITORIAL"]}',
            axis=1
        )
        df['Status'] = "active"
        
        return df 