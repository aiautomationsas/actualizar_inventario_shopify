# Grammata Inventory Update for Shopify

This project processes product data from an Excel file and generates various CSV files for updating Shopify inventory, prices, and adding new products.

## Project Structure

- `main.py`: Main script that orchestrates the data processing workflow
- `app.py`: Streamlit web interface for the application
- `data_processor.py`: Contains the DataProcessor class for handling data transformations
- `utils.py`: Utility functions for text cleaning and data processing
- `config.py`: Configuration settings and constants
- `requirements.txt`: Project dependencies

## Input Files Required

- `INFORMEWEB.xlsx`: Excel file containing product data
- `products_export_1.csv`: Shopify products export file
- `ISBN-sin-imagen.csv`: CSV file containing ISBNs without images

## Output Files Generated

- `hoja_producto_xlsx.csv`: Processed product data
- `shopify_products_export_cleaned.csv`: Cleaned Shopify export data
- `df_libros_nuevos.csv`: New books to be added to Shopify
- `df_actualizar_precio.csv`: Price updates for existing products
- `df_actualizar_inventario.csv`: Inventory updates for existing products

## Setup

1. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Place the required input files in the project directory

## Usage

### Command Line Interface
Run the main script:
```bash
python main.py
```

### Web Interface
Run the Streamlit app:
```bash
streamlit run app.py
```

The web interface provides:
- File upload functionality
- Real-time processing status
- Results summary with key metrics
- Data preview functionality
- Easy download of generated files
- Modern and user-friendly design

## Data Processing Steps

1. Load and clean product data from Excel
2. Process inventory and filter products
3. Generate Shopify-compatible data
4. Create new books list
5. Generate price updates
6. Generate inventory updates

## Configuration

You can modify the following settings in `config.py`:
- File paths
- Output file names
- Product filtering criteria
- Column mappings
- Columns to drop 