#webdriver controla chrome
from selenium import webdriver
# By busca elementos en la pagina (Imagenes, botones. etc)
from selenium.webdriver.common.by import By
#time para hacer pausas, esperar que carguen cosas
import time
#Requests para descargar las imagenes despeus
import requests
#Os para crear carpetas donde guardar las imagenes
import os



MODO_PRUEBA = False
numero_scrolls = 6
TAG = "" #Cambiar por el tag que quieras odejarlo vacio para todo ""

#Configurando chrome
options = webdriver.ChromeOptions() #Inicia chrome con configuraciones básicas
#Hace que no se abran pop ups ni notificaciones:
options.add_argument("--disable-popup-blocking")

options.add_argument("--disable-notificactions")
#Ejecuta el navegador:
driver = webdriver.Chrome(options=options)
#Va a la pagina
if TAG:
    url= f"https://rule34.xyz/{TAG}"
    print(f"Filtrando por tag: {TAG}")
else:
    url = "https://rule34.xyz/"
    print("Descargando todo (sin filtro)")
driver.get(url)
#Parte 2
#Espera a que cargue la pagina inicial
time.sleep(3)
#Numero de scrolls:
numero_scrolls = 6
try:
    print("Buscando botón 'Show More'...")
    #Busca 2 segundos el boton 'Show More':
    time.sleep(2)
    #Ve cuantas pestañas habia antes de hacer click en show more:
    pestañas_antes = len(driver.window_handles)
    print(f"Pestañas antes del click: {pestañas_antes}")

    boton = driver.find_element(By.XPATH, "//span[contains(text(), 'Show more')]")
    boton.click()
    print("Click en 'Show More' exitoso!")
    #Espera que se abra la nueva ventana
    time.sleep(3)

    #Muestra cuantas pestañas hay despues de hacer click en show more:
    pestañas_despues = len(driver.window_handles)
    print(f"Pestañas después del click: {pestañas_despues}")

    #Si hay más pestañas despues de hacer click en show more de lo que habian antes, cambia de pestaña:
    if pestañas_despues > pestañas_antes:
        print(" Se abrió nueva pestaña, cambiando...")
        #cambia a la nueva pestaña:
        driver.switch_to.window(driver.window_handles[-1])
        print("Cambiado a la pestaña nueva!")
    time.sleep(3)#<-Espera a que cargue

    #hace scroll:
    for i in range(numero_scrolls):
        print(f"Haciendo scroll {i+1}...")
        #Baja hasta el final de la pagina
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        #Busca el botón show more y hace clic:
        boton = driver.find_element(By.XPATH, "//span[contains(text(), 'Show more')]")
        boton.click()
        print("Click en 'Show More' exitoso!")
        time.sleep(2)
except Exception as e:
    print(f"No se encontró el botón o hubo error: {e}")

    #Buscar imagenes
print("\n Buscando contenido...")
imagenes = driver.find_elements(By.CSS_SELECTOR, "img.img")
print(f"Se encontraron {len(imagenes)} imágenes!")
    
    #buscar videos:
videos = driver.find_elements(By.CSS_SELECTOR, "video source")
print(f"se encontraron {len(videos)} videos")

#lista para guardar la urls:
urls_descargas = []
#Extrae urls:
for img in imagenes:
    try:
        src = img.get_attribute("src")

        if src.startswith("/"):
            url_completa = "https://rule34.xyz" + src
        else:
            url_completa = src
        if "pic256avif.avif" in url_completa:
            url_hq = url_completa.replace("pic256avif", "pic.jpg")
        elif "pic256.jpg" in url_completa:
            url_hq = url_completa.replace("pic256.jpg", "pic.jpg")
        else:
            url_hq = url_completa
        urls_descargas.append(url_hq)

    except Exception as e:
        print(f"Error al extraer la imagen: {e}")

#Extraer urls de videos:
for video in videos:
    try:
        src = video.get_attribute("src")
        if src.startswith("/"):
            url_completa = "https://rule34.xyz" + src
        else:
            url_completa = src


        if ".mov256.mp4" in url_completa:
            url_hq = url_completa.replace(".mov256.mp4", ".mov.mp4")
        elif ".mp4256.mp4" in url_completa:
            url_hq = url_completa.replace(".mp4256.mp4", ".mp4")
        else:
            url_hq = url_completa #por si tiene otro formato
        urls_descargas.append(url_hq)

    except Exception as e:
        print(f"Error al extraer video: {e}")

print(f"\n total de archivos a descargar: {len(urls_descargas)}")
print(f"\n Primeras 5 urls extraídas:")
for i, url in enumerate(urls_descargas[:5]):
    print(f"{i+1}. {url}")

print(f"\n Total de URLs extraídas: {len(urls_descargas)}")

#Crea carpeta imagenes descargadas
carpeta_imagenes = "descargas/imagenes"
carpeta_videos = "descargas/videos"

if not os.path.exists(carpeta_imagenes):
    os.makedirs(carpeta_imagenes)
    print(f"\n Carpeta '{carpeta_imagenes}' creada!")
else:
    print(f"\n Carpeta '{carpeta_imagenes}' ya existe")

if not os.path.exists(carpeta_videos):
    os.makedirs(carpeta_videos)
    print(f"Carpeta '{carpeta_videos}' creada!")
else:
    print(f"\n Carpeta '{carpeta_videos}' ya existe")

if MODO_PRUEBA:
    print(f"\n MODO PRUEBA: No se descargarán imágenes")
    print(f"Se procesarían {len(urls_descargas)} imágenes")
    print(f"\n Primeras 10 URLs (para verificar calidad):")
    for i, url in enumerate(urls_descargas[:10]):
        print(f"{i+1}. {url}")
else:
    print(f"\n Descargando {len(urls_descargas)} imágenes...")
    for i, url in enumerate(urls_descargas):
        try:
            intentos = 3
            descargado = False
            for intento in range(intentos):
                try:
                    respuesta = requests.get(url, timeout=15)
                    if respuesta.status_code == 200:
                        descargado = True
                        break
                except Exception as e:
                    if intento < intentos -1:
                        print(f"[{i+1}/{len(urls_descargas)}] Reintento {intento+1}/{intentos}...") 
                        time.sleep(2)
                    else:
                        print(f"[{i+1}/{len(urls_descargas)}] Error final: {e}")
            if not descargado:
                continue
            if descargado and respuesta.status_code == 200:
                nombre_archivo = url.split('/')[-1]
                if nombre_archivo.endswith(('.mp4', '.mov', '.webm')):
                    carpeta = carpeta_videos
                else:
                    carpeta = carpeta_imagenes
                ruta_completa = os.path.join(carpeta, nombre_archivo)

                #Verifica que no esté repetida
                if os.path.exists(ruta_completa):
                    print(f"[{i+1}/{len(urls_descargas)}] Ya existe: {nombre_archivo}")
                else:
                    #guarda img
                    with open(ruta_completa, 'wb') as archivo:
                        archivo.write(respuesta.content)

                    print(f"[{i+1}/{len(urls_descargas)}] {nombre_archivo}")
            else:
                print(f"[{i+1}/{len(urls_descargas)}] Error al descargar: {url}")
            time.sleep(0.5)
        except Exception as e:
            print(f"[{i+1}/{len(urls_descargas)}] Error: {e}")

print(f"\n ¡Descarga completada! Revisa las carpetas Imagenes:'{carpeta_imagenes}' Videos: {carpeta_videos}")

#time.sleep(10) #Espera 10 seg antes de cerrar
#input("Presiona ENTER para cerrar el navegador") #Cierra el navegador manualmente tocando enter
