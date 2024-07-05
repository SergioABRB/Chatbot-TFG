import json
from unstructured.partition.pdf import partition_pdf

def chunk_pdf_file(filename: str) -> str:
    """
    Procesa un archivo PDF y lo convierte en un fichero JSON utilizando la librería unstructured.

    Args:
    filename (str): Ruta del archivo PDF a procesar.

    Returns:
    str: Nombre del archivo JSON generado.
    """
    try:
        # Particiona el documento en sus componentes estructurales
        elements = partition_pdf(filename=filename)
    except Exception as e:
        raise IOError(f"Error al procesar el archivo PDF: {e}")

    # Nombre del archivo JSON de salida
    json_filename = filename.replace('.pdf', '.json')

    # Crear una lista para almacenar los elementos procesados
    data = []
    for element in elements:
        element_category = element.__class__.__name__
        element_text = element.text
        # Añadir un diccionario con la categoría y el texto del elemento a la lista
        data.append({
            'category': element_category,
            'text': element_text
        })

    # Guardar los datos en un archivo JSON
    with open(json_filename, 'w', encoding='utf-8') as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=4)

    return json_filename

#chunk_pdf_file(r"C:\Users\Sergio\PycharmProjects\TFG\chatbot\chunking\documentation\normativa_pfg_2017_v4.pdf")

