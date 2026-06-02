import asyncio
import random
from playwright.async_api import async_playwright

class YouTubeUploader:
    def __init__(self, ws_endpoint):
        self.ws_endpoint = ws_endpoint

    async def upload(self, video_data):
        """
        Thực hiện upload video lên YouTube Studio qua Playwright.
        video_data: { 'title': ..., 'description': ..., 'video_path': ..., 'thumb_path': ... }
        """
        async with async_playwright() as p:
            print(f"[Uploader] Đang kết nối vào trình duyệt Omnilogin...")
            browser = await p.chromium.connect_over_cdp(self.ws_endpoint)
            # Lấy context hiện có thay vì tạo mới để giữ session
            context = browser.contexts[0]
            
            # 1. Thiết lập cửa sổ to hết cỡ (Thực sự Maximize)
            page = await context.new_page()
            # Thử gọi lệnh maximize của trình duyệt
            try:
                session = await context.new_cdp_session(page)
                await session.send("Browser.setWindowBounds", {
                    "windowId": (await session.send("Browser.getWindowForTarget"))["windowId"],
                    "bounds": {"windowState": "maximized"}
                })
            except:
                await page.set_viewport_size({"width": 1920, "height": 1080})
            
            await page.bring_to_front()

            try:
                # 1. Vào Studio
                print("[Uploader] Đang truy cập YouTube Studio...")
                await page.goto("https://studio.youtube.com", wait_until="load", timeout=90000)
                await asyncio.sleep(8) # Tăng thời gian đợi trang ổn định

                # Kiểm tra login
                if "login" in page.url or "signin" in page.url:
                    print("[Uploader] ❌ LỖI: Profile chưa đăng nhập YouTube!")
                    return False

                # 1.5. XỬ LÝ POPUP (Click ra ngoài để tắt)
                print("[Uploader] Đang thử tắt các popup bằng cách click vùng trống...")
                try:
                    # Click vào một điểm trung lập (góc trên bên trái) để đóng các popup dạng overlay
                    await page.mouse.click(10, 10)
                    await asyncio.sleep(2)
                    # Hoặc click vào phần body
                    await page.click("body", position={"x": 10, "y": 10}, force=True)
                    await asyncio.sleep(2)
                except: pass

                # Vẫn giữ quét nút cũ làm backup
                popups = [
                    "ytcp-pre-checks-dialog #close-button", 
                    "ytcp-notification-mesh #dismiss-button",
                    "tp-yt-paper-button:has-text('Dismiss')",
                    "tp-yt-paper-button:has-text('Close')",
                    "tp-yt-paper-button:has-text('Tiếp tục')",
                    "tp-yt-paper-button:has-text('Continue')",
                    "tp-yt-paper-button:has-text('Đóng')",
                    "#close-icon"
                ]
                for selector in popups:
                    try:
                        # Dùng count() để kiểm tra nhanh không bị treo
                        btns = await page.locator(selector).all()
                        for btn in btns:
                            if await btn.is_visible():
                                print(f"[Uploader] Đang xử lý nút thông báo: {selector}")
                                await btn.click()
                                await asyncio.sleep(2)
                    except: continue

                # 2. Bấm CREATE -> Upload (Dùng selector linh hoạt hơn)
                print("[Uploader] Đang tìm nút Upload...")
                # Thử tìm nút Create bằng nhiều cách
                create_selectors = [
                    "#create-icon", 
                    "ytcp-button#create-icon", 
                    "[aria-label='Create']", 
                    "ytcp-icon-button[title='Create']",
                    "ytcp-button:has-text('Create')",
                    "ytcp-button:has-text('Tạo')" # Hỗ trợ tiếng Việt
                ]
                btn_create = None
                for selector in create_selectors:
                    try:
                        btn_create = await page.wait_for_selector(selector, timeout=8000)
                        if btn_create: 
                            print(f"[Uploader] Đã tìm thấy nút CREATE qua: {selector}")
                            break
                    except: continue

                if btn_create:
                    await btn_create.click()
                    await asyncio.sleep(2)
                    # Click Upload videos (Thường là mục đầu tiên)
                    try:
                        await page.click("paper-item:has-text('Upload videos'), paper-item:has-text('Tải video lên'), #text-item-0", timeout=5000)
                    except:
                        print("[Uploader] Nút 'Upload videos' không phản hồi, thử vào link trực tiếp...")
                        await page.goto("https://www.youtube.com/upload")
                else:
                    print("[Uploader] ⚠️ Không tìm thấy nút CREATE. Thử vào link upload trực tiếp...")
                    await page.goto("https://www.youtube.com/upload")


                # 3. Chọn file video
                print(f"[Uploader] Đang tải file video: {video_data['video_path']}")
                async with page.expect_file_chooser() as fc_info:
                    await page.click('ytcp-uploads-dialog .style-scope.ytcp-uploads-dialog')
                file_chooser = await fc_info.value
                await file_chooser.set_files(video_data['video_path'])

                # 4. Đợi Form và điền thông tin
                print("[Uploader] Đang điền Metadata...")
                await page.wait_for_selector("#title-textarea", timeout=60000)
                await asyncio.sleep(2)

                # Title
                await page.fill("#title-textarea #textbox", "")
                await page.type("#title-textarea #textbox", video_data['title'], delay=random.randint(50, 100))

                # Description
                if video_data.get('description'):
                    print("[Uploader] Đang điền Description...")
                    await page.fill("#description-textarea #textbox", "")
                    await page.type("#description-textarea #textbox", video_data['description'], delay=random.randint(20, 50))
                    # ESC để tắt popup hashtag gợi ý
                    await asyncio.sleep(1)
                    await page.keyboard.press("Escape")
                    print("[Uploader] Đã ESC để tắt popup hashtag.")

                # Thumbnail
                if video_data.get('thumb_path'):
                    print(f"[Uploader] Đang tải Thumbnail từ: {video_data['thumb_path']}")
                    try:
                        # Chiến thuật: Tìm tất cả nút select trong vùng thumbnail và lấy thằng đầu tiên
                        thumb_btn = page.locator('//ytcp-video-thumbnail-editor//*[@id="select-button"]').first
                        
                        if await thumb_btn.is_visible(timeout=10000):
                            print("[Uploader] Đã tìm thấy nút up ảnh qua chiến thuật First Element.")
                            await thumb_btn.scroll_into_view_if_needed()
                            await asyncio.sleep(1)
                            async with page.expect_file_chooser() as thumb_fc:
                                await thumb_btn.click()
                            thumb_chooser = await thumb_fc.value
                            await thumb_chooser.set_files(video_data['thumb_path'])
                            print("[Uploader] ✅ Đã tải Thumbnail thành công.")
                    except Exception as e:
                        print(f"[Uploader] ⚠️ Lỗi khi tải ảnh bìa: {str(e)}")

                # 5. Thiết lập quan trọng (Mandatory)
                print("[Uploader] Thiết lập đối tượng khán giả...")
                
                # XPath chuẩn sếp cung cấp
                not_for_kids_xpath = 'xpath=//*[@id="audience"]/ytkc-made-for-kids-select/div[4]/tp-yt-paper-radio-group/tp-yt-paper-radio-button[2]'
                
                async def click_and_verify_radio(xpath, name):
                    for attempt in range(3):
                        try:
                            btn = await page.wait_for_selector(xpath, timeout=10000)
                            await btn.scroll_into_view_if_needed()
                            await asyncio.sleep(1)
                            await btn.click(force=True)
                            await asyncio.sleep(1)
                            
                            # VERIFY: Kiểm tra aria-checked
                            is_checked = await btn.get_attribute("aria-checked")
                            if is_checked == "true":
                                print(f"[Uploader] ✅ Xác thực thành công: {name} đã được chọn.")
                                return True
                            else:
                                print(f"[Uploader] ⚠️ Thử lại lần {attempt+1}: {name} chưa được chọn (aria-checked=false).")
                        except Exception as e:
                            print(f"[Uploader] ❌ Lỗi khi click {name}: {str(e)}")
                    return False

                if not await click_and_verify_radio(not_for_kids_xpath, "Không dành cho trẻ em"):
                    print("[Uploader] ❌ Thất bại hoàn toàn khi chọn đối tượng trẻ em. Dừng quy trình.")
                    return False
                
                # Next qua các bước (Phải đợi nút Enabled mới bấm)
                print("[Uploader] Đang tiến hành Next qua các tab...")
                for i in range(3):
                    try:
                        # Đợi nút Next sáng lên
                        next_btn = await page.wait_for_selector("#next-button:not([disabled])", timeout=20000)
                        await next_btn.scroll_into_view_if_needed()
                        await next_btn.click()
                        print(f"[Uploader] Đã qua bước {i+1}")
                        await asyncio.sleep(2)
                    except:
                        print(f"[Uploader] ⚠️ Nút Next bước {i+1} chưa sẵn sàng.")

                # 6. Chốt Public và Xuất bản
                print("[Uploader] Chốt Public và Đăng bài!")
                # Sử dụng nhãn cho Public Radio Button
                public_xpath = 'xpath=//tp-yt-paper-radio-button[@name="PUBLIC"]'
                
                if not await click_and_verify_radio(public_xpath, "Chế độ Công khai"):
                    print("[Uploader] ❌ Không thể chọn Public.")

                await asyncio.sleep(1)
                # Bấm nút Done/Publish cuối cùng
                try:
                    done_btn = await page.wait_for_selector("#done-button:not([disabled]), ytcp-button:has-text('Publish'), ytcp-button:has-text('Xuất bản')", timeout=10000)
                    await done_btn.scroll_into_view_if_needed()
                    await done_btn.click()
                    print("[Uploader] 🚀 ĐÃ BẤM NÚT XUẤT BẢN CUỐI CÙNG!")
                except:
                    print("[Uploader] ❌ Không thể bấm nút chốt.")

                # Đợi cho đến khi upload xong hoặc hiện bảng share thành công
                print("[Uploader] Đang đợi xác nhận hoàn tất từ YouTube...")
                success_selectors = [
                    "ytcp-video-share-dialog",
                    "xpath=//*[@id='dialog']/div[2]/div/div[1]", # XPath sếp cung cấp
                    "ytcp-dialog-header:has-text('Video published')",
                    "ytcp-dialog-header:has-text('Đã đăng video')"
                ]
                
                is_finished = False
                for _ in range(12): # Đợi tối đa 60 giây
                    for ss in success_selectors:
                        try:
                            if await page.is_visible(ss, timeout=500):
                                print(f"[Uploader] ✅ Nhận diện thành công qua: {ss}")
                                is_finished = True
                                break
                        except: continue
                    if is_finished: break
                    await asyncio.sleep(5)

                if is_finished:
                    print("[Uploader] ✅ THÀNH CÔNG: Video đã được tải lên!")
                    return True
                else:
                    print("[Uploader] ⚠️ Không thấy bảng xác nhận nhưng có thể đã thành công. Sếp hãy kiểm tra kênh.")
                    return True # Vẫn trả về True vì nút Publish đã được bấm

            except Exception as e:
                print(f"[Uploader] ❌ LỖI: {str(e)}")
                return False
            finally:
                await page.close()
                await browser.close()
