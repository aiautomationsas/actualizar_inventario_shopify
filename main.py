"""Main script for processing product data and generating Shopify exports."""

import pandas as pd
from data_processor import DataProcessor
from config import (
    EXCEL_FILE, SHOPIFY_EXPORT_FILE, ISBN_NO_IMAGE_FILE,
    OUTPUT_PRODUCTS, OUTPUT_SHOPIFY_CLEANED, OUTPUT_NEW_BOOKS,
    OUTPUT_PRICE_UPDATE, OUTPUT_INVENTORY_UPDATE
)

def main():
    """Main function to orchestrate the data processing workflow."""
    # Initialize data processor
    processor = DataProcessor(EXCEL_FILE)
    
    # Process inventory and filter products
    processor.process_inventory()
    processor.filter_products()
    
    # Rename columns and clean data
    processor.rename_columns()
    processor.add_year_column()
    processor.drop_unnecessary_columns()
    processor.clean_author_data()
    
    # Save processed products
    processor.df.to_csv(OUTPUT_PRODUCTS, index=False)
    
    # Process Shopify export
    shopify_df = processor.prepare_shopify_export(SHOPIFY_EXPORT_FILE)
    shopify_df.to_csv(OUTPUT_SHOPIFY_CLEANED, index=False)
    
    # Create new books DataFrame
    df_libros_nuevos = processor.create_new_books_df(shopify_df, ISBN_NO_IMAGE_FILE)
    df_libros_nuevos = processor.create_shopify_columns(df_libros_nuevos)
    
    # Remove original columns
    columns_to_remove = ['ISBN', 'AÑO', 'NOMBRE_LIBRO', 'EDITORIAL', 
                        'CATEGORIA', 'AUTOR', 'PVP', 'INVENTARIO']
    df_libros_nuevos = df_libros_nuevos.drop(columns=columns_to_remove)
    df_libros_nuevos.to_csv(OUTPUT_NEW_BOOKS, index=False)
    
    # Create price update DataFrame
    df_actualizar_precio = shopify_df[['Handle', 'Title', 'Option1 Name', 
                                      'Option1 Value', 'Option2 Name', 
                                      'Option2 Value', 'Option3 Name', 
                                      'Option3 Value', 'ISBN']].copy()
    
    # Update prices
    df_actualizar_precio['Variant Price'] = df_actualizar_precio['ISBN'].apply(
        lambda x: processor.df.loc[processor.df['ISBN'] == x, 'PVP'].values[0] 
        if x in processor.df['ISBN'].values else 0
    )
    
    # Filter and save price updates
    df_actualizar_precio = df_actualizar_precio[df_actualizar_precio['Variant Price'] > 5000]
    df_actualizar_precio = df_actualizar_precio.drop('ISBN', axis=1)
    df_actualizar_precio.to_csv(OUTPUT_PRICE_UPDATE, index=False)
    
    # Create inventory update DataFrame
    df_actualizar_inventario = shopify_df[['Handle', 'Title', 'Option1 Name', 
                                          'Option1 Value', 'ISBN']].copy()
    
    # Add required columns
    df_actualizar_inventario['Option2 Name'] = ''
    df_actualizar_inventario['Option2 Value'] = ''
    df_actualizar_inventario['Option3 Name'] = ''
    df_actualizar_inventario['Option3 Value'] = ''
    df_actualizar_inventario['SKU'] = ''
    df_actualizar_inventario['HS Code'] = ''
    df_actualizar_inventario['COO'] = ''
    df_actualizar_inventario['Location'] = 'Estadio'
    df_actualizar_inventario['Incoming'] = 0
    df_actualizar_inventario['Unavailable'] = 0
    df_actualizar_inventario['Committed'] = 0
    
    # Update inventory
    df_actualizar_inventario['Available'] = df_actualizar_inventario['ISBN'].apply(
        lambda x: processor.df.loc[processor.df['ISBN'] == x, 'INVENTARIO'].values[0] 
        if x in processor.df['ISBN'].values else 0
    )
    df_actualizar_inventario['On hand'] = df_actualizar_inventario['Available']
    
    # Save inventory updates
    df_actualizar_inventario.to_csv(OUTPUT_INVENTORY_UPDATE, index=False)

if __name__ == "__main__":
    main() 