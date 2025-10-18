import streamlit as st
import pandas as pd
from data_processor import DataProcessor
import os
from datetime import datetime

# Set page config
st.set_page_config(
    page_title="Grammata Inventory Manager",
    page_icon="📚",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        margin-top: 1rem;
    }
    .reportview-container {
        background: #f0f2f6;
    }
    .stProgress .st-bo {
        background-color: #ff4b4b;
    }
    </style>
""", unsafe_allow_html=True)

def process_files(excel_file, shopify_file, isbn_file):
    """Process the files and return the results."""
    try:
        # Initialize processor
        processor = DataProcessor(excel_file)
        
        # Process inventory and filter products
        processor.process_inventory()
        processor.filter_products()
        
        # Rename columns and clean data
        processor.rename_columns()
        processor.add_year_column()
        processor.drop_unnecessary_columns()
        processor.clean_author_data()
        
        # Process Shopify export
        shopify_df = processor.prepare_shopify_export(shopify_file)
        
        # Create new books DataFrame
        df_libros_nuevos = processor.create_new_books_df(shopify_df, isbn_file)
        df_libros_nuevos = processor.create_shopify_columns(df_libros_nuevos)
        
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
        
        return {
            'products': processor.df,
            'shopify_cleaned': shopify_df,
            'new_books': df_libros_nuevos,
            'price_updates': df_actualizar_precio,
            'inventory_updates': df_actualizar_inventario
        }
    except Exception as e:
        st.error(f"Error processing files: {str(e)}")
        return None

def save_results(results, output_dir):
    """Save the results to CSV files."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs(output_dir, exist_ok=True)
    
    files = {
        'products': f'hoja_producto_xlsx_{timestamp}.csv',
        'shopify_cleaned': f'shopify_products_export_cleaned_{timestamp}.csv',
        'new_books': f'df_libros_nuevos_{timestamp}.csv',
        'price_updates': f'df_actualizar_precio_{timestamp}.csv',
        'inventory_updates': f'df_actualizar_inventario_{timestamp}.csv'
    }
    
    for key, filename in files.items():
        if key in results:
            results[key].to_csv(os.path.join(output_dir, filename), index=False)
    
    return files

def main():
    st.title("📚 Grammata Inventory Manager")
    st.markdown("---")
    
    # File upload section
    st.header("1. Upload Files")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        excel_file = st.file_uploader("Upload INFORMEWEB.xlsx", type=['xlsx'])
    with col2:
        shopify_file = st.file_uploader("Upload products_export_1.csv", type=['csv'])
    with col3:
        isbn_file = st.file_uploader("Upload ISBN-sin-imagen.csv", type=['csv'])
    
    # Process button
    if excel_file and shopify_file and isbn_file:
        if st.button("Process Files", type="primary"):
            with st.spinner("Processing files..."):
                # Save uploaded files temporarily
                temp_dir = "temp"
                os.makedirs(temp_dir, exist_ok=True)
                
                excel_path = os.path.join(temp_dir, "INFORMEWEB.xlsx")
                shopify_path = os.path.join(temp_dir, "products_export_1.csv")
                isbn_path = os.path.join(temp_dir, "ISBN-sin-imagen.csv")
                
                with open(excel_path, "wb") as f:
                    f.write(excel_file.getbuffer())
                with open(shopify_path, "wb") as f:
                    f.write(shopify_file.getbuffer())
                with open(isbn_path, "wb") as f:
                    f.write(isbn_file.getbuffer())
                
                # Process files
                results = process_files(excel_path, shopify_path, isbn_path)
                
                if results:
                    st.success("Files processed successfully!")
                    
                    # Save results
                    output_dir = "output"
                    files = save_results(results, output_dir)
                    
                    # Display results
                    st.header("2. Results Summary")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Products", len(results['products']))
                        st.metric("New Books", len(results['new_books']))
                    with col2:
                        st.metric("Price Updates", len(results['price_updates']))
                        st.metric("Inventory Updates", len(results['inventory_updates']))
                    with col3:
                        st.metric("Shopify Products", len(results['shopify_cleaned']))
                    
                    # Download section
                    st.header("3. Download Results")
                    for key, filename in files.items():
                        if key in results:
                            csv = results[key].to_csv(index=False)
                            st.download_button(
                                label=f"Download {filename}",
                                data=csv,
                                file_name=filename,
                                mime="text/csv"
                            )
                    
                    # Data preview
                    st.header("4. Data Preview")
                    preview_tab = st.selectbox(
                        "Select data to preview",
                        ["Products", "New Books", "Price Updates", "Inventory Updates"]
                    )
                    
                    if preview_tab == "Products":
                        st.dataframe(results['products'].head())
                    elif preview_tab == "New Books":
                        st.dataframe(results['new_books'].head())
                    elif preview_tab == "Price Updates":
                        st.dataframe(results['price_updates'].head())
                    elif preview_tab == "Inventory Updates":
                        st.dataframe(results['inventory_updates'].head())
    
    # Add footer
    st.markdown("---")
    st.markdown("Made with ❤️ by Grammata")

if __name__ == "__main__":
    main() 