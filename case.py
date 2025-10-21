from playwright.sync_api import sync_playwright, expect, TimeoutError as PlaywrightTimeoutError
import re
import time

def qa_test():
    with sync_playwright() as p:
        # Tarayıcıyı açıyoruz
        browser = p.chromium.launch(headless=False, slow_mo=400)
        context = browser.new_context()
        page = context.new_page()

        print("Web sitesine gidiliyor...")
        page.goto("https://useinsider.com/", timeout=60000)

        # Cookie banner varsa kapat
        try:
            page.locator("button:has-text('Accept All')").click(timeout=5000)
            print("✅ Cookie banner kapatıldı.")
        except PlaywrightTimeoutError:
            print("Cookie banner görünmedi, devam ediliyor.")

        # Ana sayfa başlığı kontrolü
        try:
            expect(page).to_have_title(re.compile("Insider", re.IGNORECASE))
            print("✅ Ana sayfa başarıyla açıldı.")
        except Exception as e:
            print(f"⚠️ Ana sayfa başlık kontrolü başarısız: {e}")

        # Üst menüden Company > Careers sayfasına git
        try:
            page.get_by_role("link", name="Company").hover()
            page.get_by_role("link", name="Careers").click()
            page.wait_for_load_state("networkidle")
            print("✅ Careers sayfası açıldı.")
        except Exception as e:
            print(f"❌ Careers sayfasına geçilemedi: {e}")

        # Eğer tekrar cookie banner çıkarsa kapat
        try:
            page.locator("button:has-text('Accept All')").click(timeout=3000)
            print("✅ Cookie banner ikinci kez kapatıldı.")
        except PlaywrightTimeoutError:
            pass

        # See all teams butonuna tıkla
        try:
            page.locator("text=See all teams").click()
            page.wait_for_load_state("networkidle")
            print("✅ 'See all teams' butonuna tıklandı.")
        except Exception as e:
            print(f"⚠️ 'See all teams' butonuna tıklanamadı: {e}")

        # Quality Assurance ekibini bul ve tıkla
        try:
            qa_team = page.locator("h3", has_text=re.compile("Quality Assurance", re.IGNORECASE))
            qa_team.scroll_into_view_if_needed()
            qa_team.click()
            page.wait_for_load_state("networkidle")
            print("✅ 'Quality Assurance' sayfası açıldı.")
        except Exception as e:
            print(f"⚠️ 'Quality Assurance' tıklanamadı: {e}")

        # See all QA jobs butonuna tıkla
        try:
            page.locator("text=See all QA jobs").click()
            page.wait_for_load_state("networkidle")
            print("✅ 'See all QA jobs' butonuna tıklandı.")
        except Exception as e:
            print(f"⚠️ 'See all QA jobs' adımı başarısız: {e}")

        # Filter by Location kısmından Istanbul seç
        try:
            location_filter = page.locator("select#filter-by-location")
            location_filter.select_option(label=re.compile("Istanbul, Turkiye", re.IGNORECASE))
            print("✅ İstanbul, Turkiye seçildi.")
        except Exception:
            print("⚠️ İstanbul, Turkiye filtre seçimi başarısız olabilir, kontrol et.")

        # QA ilanlarını kontrol et
        time.sleep(3)
        jobs = page.locator("div.position-list-item")
        job_count = jobs.count()

        if job_count > 0:
            print(f"🎯 Test Başarılı: {job_count} adet QA ilanı bulundu.")
        else:
            print("❌ Test Başarısız: QA ilanı bulunamadı.")
            page.screenshot(path="no_jobs_debug.png")
            print("📸 Ekran görüntüsü kaydedildi: no_jobs_debug.png")

        # Tarayıcıyı kapat
        browser.close()
        print("Tarayıcı kapatıldı, test tamamlandı.")
    
if __name__ == "__main__":
    qa_test()
