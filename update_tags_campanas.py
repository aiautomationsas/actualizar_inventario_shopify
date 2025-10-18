import pandas as pd
import sys
from typing import List, Dict, Tuple
import os

def clean_isbn(isbn: str) -> str:
    """
    Clean ISBN by removing apostrophes and whitespace.
    
    Args:
        isbn (str): ISBN to clean
        
    Returns:
        Cleaned ISBN string
    """
    return str(isbn).strip().replace("'", "").replace('"', '')

def read_campaign_sheets(xlsx_file: str) -> Dict[str, List[str]]:
    """
    Read ISBN numbers from all sheets in the Excel file.
    Each sheet name represents a campaign.
    
    Args:
        xlsx_file (str): Path to the Excel file
        
    Returns:
        Dictionary with sheet names as keys and lists of ISBNs as values
    """
    # Read all sheets from the Excel file
    xlsx = pd.ExcelFile(xlsx_file)
    campaign_isbns = {}
    
    for sheet_name in xlsx.sheet_names:
        df = pd.read_excel(xlsx_file, sheet_name=sheet_name)
        
        # Verify that 'ISBN' column exists
        if 'ISBN' not in df.columns:
            print(f"Warning: Sheet '{sheet_name}' does not have an 'ISBN' column. Skipping...")
            continue
            
        # Clean ISBNs from the sheet
        isbns = [clean_isbn(isbn) for isbn in df['ISBN'].astype(str)]
        campaign_isbns[sheet_name] = isbns
        
        # Print debug information
        print(f"\nHoja '{sheet_name}':")
        print(f"Total ISBNs leídos: {len(isbns)}")
        print(f"Primeros 5 ISBNs como ejemplo: {isbns[:5]}")
    
    return campaign_isbns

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

def process_csv(csv_file: str, campaign_isbns: Dict[str, List[str]], output_file: str) -> Dict[str, int]:
    """
    Process the CSV file and update tags based on ISBN matches for each campaign.
    
    Args:
        csv_file (str): Path to input CSV file
        campaign_isbns (Dict[str, List[str]]): Dictionary of campaign names and their ISBNs
        output_file (str): Path to output CSV file
        
    Returns:
        Dictionary with campaign names and count of updates for each
    """
    # Read CSV and select only required columns
    columns_to_keep = [
        'Handle', 'Title', 
        'Option1 Name', 'Option1 Value', 'Option1 Linked To',
        'Option2 Name', 'Option2 Value', 'Option2 Linked To',
        'Option3 Name', 'Option3 Value', 'Option3 Linked To',
        'Tags', 'Variant Barcode'
    ]
    
    products_df = pd.read_csv(csv_file)
    updated_df = products_df[columns_to_keep].copy()
    
    # Clean Variant Barcode
    updated_df['Variant Barcode'] = updated_df['Variant Barcode'].apply(clean_isbn)
    
    # Track updates for each campaign
    update_counts = {}
    any_updates = False
    
    # Update tags for each campaign
    for campaign, isbns in campaign_isbns.items():
        print(f"\nProcesando campaña: {campaign}")
        print("-" * 50)
        
        # Find matches and update tags
        mask_campaign = updated_df['Variant Barcode'].isin(isbns)
        updated_df.loc[mask_campaign, 'Tags'] = updated_df.loc[mask_campaign, 'Tags'].apply(
            lambda x: update_tag(x, campaign)
        )
        update_counts[campaign] = mask_campaign.sum()
        any_updates = any_updates | mask_campaign
        
        # Show updated books
        print("\nLibros actualizados:")
        print(f"Total: {mask_campaign.sum()}")
        if mask_campaign.sum() > 0:
            updated_books = updated_df[mask_campaign][['Title', 'Variant Barcode']]
            for _, book in updated_books.iterrows():
                print(f"✓ {book['Title']} (ISBN: {book['Variant Barcode']})")
        
        # Show not found ISBNs
        found_isbns = set(updated_df[mask_campaign]['Variant Barcode'].tolist())
        not_found_isbns = set(isbns) - found_isbns
        print(f"\nISBNs no encontrados en el archivo de productos:")
        print(f"Total: {len(not_found_isbns)}")
        for isbn in not_found_isbns:
            print(f"✗ ISBN: {isbn}")
    
    # Save only updated records
    updated_records = updated_df[any_updates]
    if not updated_records.empty:
        updated_records.to_csv(output_file, index=False)
        print(f"\nArchivo guardado: {output_file}")
        print("\nResumen de actualizaciones por campaña:")
        for campaign, count in update_counts.items():
            print(f"- {campaign}: {count} productos actualizados")
    else:
        print("\nNo se encontraron productos para actualizar")
    
    return update_counts

def main():
    """
    Main function to orchestrate the tag update process.
    """
    # Rutas fijas de los archivos
    excel_file = "documentos/campanas/campanas_descuentos.xlsx"
    csv_file = "products_export_1.csv"
    output_file = "updated_products.csv"
    
    try:
        # Read campaign data from Excel
        print(f"\nLeyendo campañas desde: {excel_file}")
        campaign_isbns = read_campaign_sheets(excel_file)
        
        if not campaign_isbns:
            print("No se encontraron hojas válidas con columna 'ISBN' en el archivo Excel")
            sys.exit(1)
            
        # Process the CSV file
        print(f"\nProcesando archivo: {csv_file}")
        update_counts = process_csv(csv_file, campaign_isbns, output_file)
        
        # Print summary
        print(f"\nTags actualizados exitosamente. Nuevo archivo creado: {output_file}")
        print(f"\nResumen de cambios:")
        for campaign, count in update_counts.items():
            print(f"Productos etiquetados como '{campaign}': {count}")
        
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
