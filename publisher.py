import sys, os, threading
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def start_publisher(i, hub_url, url, headless=False):
    """
    Tek bir publisher session'ını başlatır
    """
    options = Options()

    # Temel ayarlar
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--ignore-certificate-errors")

    # Medya izinleri - autoplay ve kamera/mikrofon
    options.add_argument("--autoplay-policy=no-user-gesture-required")
    options.add_argument("--allow-running-insecure-content")

    # Fake media stream ayarları (HEADLESS/NON-HEADLESS İÇİN GEREKLİ)
    options.add_argument("--use-fake-ui-for-media-stream")
    options.add_argument("--use-fake-device-for-media-stream")

    # Video için fake stream (önemli!)
    # Varsayılan olarak yeşil ekran oluşturur
    options.add_argument("--enable-usermedia-screen-capturing")

    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")

    # Detach kullanma, thread yönetimini bozabilir
    # options.add_experimental_option("detach", True)  # Kaldırıldı

    # Site izinlerini otomatik kabul et
    prefs = {
        "profile.default_content_setting_values.media_stream_mic": 1,
        "profile.default_content_setting_values.media_stream_camera": 1,
        "profile.default_content_setting_values.notifications": 1
    }
    options.add_experimental_option("prefs", prefs)

    driver = webdriver.Remote(
        command_executor=hub_url,
        options=options
    )

    try:
        driver.get(url)
        wait = WebDriverWait(driver, 40)

        # iframe varsa ilkine geç
        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        if iframes:
            print(f"Publisher {i}: Found {len(iframes)} iframes, switching to first...")
            driver.switch_to.frame(iframes[0])

        # Buton tıklanabilir olana kadar bekle
        button = wait.until(
            EC.element_to_be_clickable((By.ID, "start_publish_button"))
        )
        button.click()
        print(f"Publisher {i} started successfully")

        time.sleep(500)  # yayın süresi

    except Exception as e:
        print(f"Publisher {i} error: {e}")
        # Hata durumunda ekran görüntüsü al (debugging için)
        try:
            driver.save_screenshot(f"publisher_{i}_error.png")
        except:
            pass
    finally:
        driver.quit()


if __name__ == "__main__":
    headless = False
    if len(sys.argv) > 1 and sys.argv[1].lower() == "headless":
        headless = True

    hub_url = os.environ.get("SELENIUM_HUB_URL", "http://54.36.113.71:31901")
    url = os.environ.get("PUBLISH_URL", "https://ovh36.antmedia.io:5443/live/")
    session_count = int(os.environ.get("PUBLISHERS_PER_POD", "50"))

    threads = []
    for i in range(session_count):
        t = threading.Thread(target=start_publisher, args=(i, hub_url, url, headless))
        t.start()
        threads.append(t)
        # Thread'ler arasında küçük gecikme (aynı anda başlatmayı önler)
        time.sleep(0.5)

    for t in threads:
        t.join()