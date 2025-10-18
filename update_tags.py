import pandas as pd
import sys
from typing import List, Tuple

def clean_isbn(isbn: str) -> str:
    """
    Clean ISBN by removing apostrophes and whitespace.
    
    Args:
        isbn (str): ISBN to clean
        
    Returns:
        Cleaned ISBN string
    """
    return str(isbn).strip().replace("'", "").replace('"', '')

def read_excel_sheets(xlsx_file: str) -> Tuple[List[str], List[str]]:
    """
    Read ISBN numbers from both sheets of the Excel file.
    
    Args:
        xlsx_file (str): Path to the Excel file
        
    Returns:
        Tuple containing lists of ISBNs from novedades and destacados sheets
    """
    novedades_df = pd.read_excel(xlsx_file, sheet_name='novedades')
    destacados_df = pd.read_excel(xlsx_file, sheet_name='destacados')
    
    # Clean ISBNs from both sheets
    novedades_isbn = [clean_isbn(isbn) for isbn in novedades_df.iloc[:, 0].astype(str)]
    destacados_isbn = [clean_isbn(isbn) for isbn in destacados_df.iloc[:, 0].astype(str)]
    
    # Print some debug information
    print(f"\nPrimeros 5 ISBNs de novedades: {novedades_isbn[:5]}")
    print(f"Primeros 5 ISBNs de destacados: {destacados_isbn[:5]}")
    
    return novedades_isbn, destacados_isbn

def update_tag(current_tags: str, new_tag: str) -> str:
    """
    Update tags by adding a new tag if it doesn't exist.
    
    Args:
        current_tags (str): Current tags string
        new_tag (str): New tag to add
        
    Returns:
        Updated tags string
    """
    if pd.isna(current_tags):
        return new_tag
    current_tags_list = current_tags.split(', ')
    if new_tag not in current_tags_list:
        current_tags_list.append(new_tag)
    return ', '.join(current_tags_list)

def process_csv(csv_file: str, novedades_isbn: List[str], 
                destacados_isbn: List[str], output_file: str) -> Tuple[int, int]:
    """
    Process the CSV file and update tags based on ISBN matches.
    
    Args:
        csv_file (str): Path to input CSV file
        novedades_isbn (List[str]): List of ISBNs from novedades sheet
        destacados_isbn (List[str]): List of ISBNs from destacados sheet
        output_file (str): Path to output CSV file
        
    Returns:
        Tuple containing count of novedades and destacados updates
    """
    # Read CSV and select only required columns
    columns_to_keep = [
        'Handle', 'Title', 
        'Option1 Name', 'Option1 Value', 'Option1 Linked To',
        'Option2 Name', 'Option2 Value', 'Option2 Linked To',
        'Option3 Name', 'Option3 Value', 'Option3 Linked To',
        'Tags', 'Variant Barcode'  # Incluimos Variant Barcode temporalmente para el procesamiento
    ]
    
    products_df = pd.read_csv(csv_file)
    updated_df = products_df[columns_to_keep].copy()
    
    # Clean Variant Barcode
    updated_df['Variant Barcode'] = updated_df['Variant Barcode'].apply(clean_isbn)
    
    # Update tags for novedades and destacados
    mask_novedades = updated_df['Variant Barcode'].isin(novedades_isbn)
    updated_df.loc[mask_novedades, 'Tags'] = updated_df.loc[mask_novedades, 'Tags'].apply(
        lambda x: update_tag(x, 'novedad')
    )
    
    mask_destacados = updated_df['Variant Barcode'].isin(destacados_isbn)
    updated_df.loc[mask_destacados, 'Tags'] = updated_df.loc[mask_destacados, 'Tags'].apply(
        lambda x: update_tag(x, 'destacado')
    )
    
    # Create mask for all updated records
    mask_updated = mask_novedades | mask_destacados
    
    # Filter only updated records
    updated_records = updated_df[mask_updated].copy()
    
    # Print detailed results
    print("\nLibros actualizados como 'novedad':")
    print(f"Total: {mask_novedades.sum()}")
    novedad_books = updated_df[mask_novedades][['Title', 'Variant Barcode']]
    for _, book in novedad_books.iterrows():
        print(f"- {book['Title']} (ISBN: {book['Variant Barcode']})")
    
    print("\nLibros actualizados como 'destacado':")
    print(f"Total: {mask_destacados.sum()}")
    destacado_books = updated_df[mask_destacados][['Title', 'Variant Barcode']]
    for _, book in destacado_books.iterrows():
        print(f"- {book['Title']} (ISBN: {book['Variant Barcode']})")
    
    # Remove Variant Barcode before saving
    updated_records = updated_records.drop('Variant Barcode', axis=1)
    
    # Save only the updated records
    updated_records.to_csv(output_file, index=False)
    
    print(f"\nSe exportaron {len(updated_records)} registros al archivo {output_file}")
    
    return mask_novedades.sum(), mask_destacados.sum()

def main():
    """Main function to orchestrate the tag update process."""
    # Rutas fijas de los archivos
    xlsx_file = "documentos/novedades-destacados/novedades-destacados.xlsx"
    csv_file = "products_export_1.csv"
    output_file = "updated_products.csv"
    
    try:
        # Read Excel sheets
        print("Reading Excel file...")
        novedades_isbn, destacados_isbn = read_excel_sheets(xlsx_file)
        
        # Process CSV and update tags
        print("Updating tags...")
        novedades_count, destacados_count = process_csv(
            csv_file, novedades_isbn, destacados_isbn, output_file
        )
        
        # Print summary
        print(f"\nTags updated successfully. New file created: {output_file}")
        print(f"\nSummary of changes:")
        print(f"Products tagged as 'novedad': {novedades_count}")
        print(f"Products tagged as 'destacado': {destacados_count}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 