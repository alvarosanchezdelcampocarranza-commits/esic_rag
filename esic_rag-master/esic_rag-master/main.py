import src.acquisition as acquisition
import src.preprocessing as preprocessing
import src.rag as rag


def main():
    print("1. Iniciando crawler...")
    links_por_categoria = acquisition.crawlear()

    print("2. Iniciando scraper...")
    datos = acquisition.obtener_datos(links_por_categoria)

    print("3. Iniciando preprocesamiento...")
    datos_limpios = preprocessing.transformar_dataset(datos)

    print("4. Ejecutando RAG...")
    rag.consultar(datos_limpios)

    print("¡Proceso terminado con éxito!")


if __name__ == "__main__":
    main()