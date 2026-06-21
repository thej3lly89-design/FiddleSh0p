// ===== فیلدهای داینامیک با لینک آپلود =====
const createFieldsForProduct = (type) => {
  switch (type) {
    case 'profile':
      return `
        <div class="form-group">
          <label for="theme-color">تم رنگی پروفایل</label>
          <input id="theme-color" name="themeColor" type="text" placeholder="مثلاً نارنجی، بنفش، متالیک" required>
        </div>
        <div class="form-group">
          <label>آپلود اسکین</label>
          <div class="upload-group">
            <p style="color:#888;font-size:0.85rem;margin-bottom:5px;">
              📤 برای آپلود فایل به 
              <a href="https://uploadkon.ir" target="_blank" style="color:#ff9100;font-weight:700;">uploadkon.ir</a> 
              بروید و فایل را آپلود کنید.
            </p>
            <div class="upload-link-input">
              <input id="profile-skin-link" name="skinLink" type="url" placeholder="لینک فایل آپلود شده را اینجا وارد کنید" required>
              <button type="button" class="btn-upload-link" onclick="window.open('https://uploadkon.ir','_blank')">
                📤 رفتن به آپلود
              </button>
            </div>
          </div>
        </div>
      `;
    case 'thumbnail':
      return `
        <div class="form-group">
          <label for="thumbnail-title">عنوان تامنیل</label>
          <input id="thumbnail-title" name="thumbnailTitle" type="text" placeholder="مثلاً ورود به دنیای ماینکرافت" required>
        </div>
        <div class="form-group">
          <label>آپلود اسکین</label>
          <div class="upload-group">
            <p style="color:#888;font-size:0.85rem;margin-bottom:5px;">
              📤 برای آپلود فایل به 
              <a href="https://uploadkon.ir" target="_blank" style="color:#ff9100;font-weight:700;">uploadkon.ir</a> 
              بروید و فایل را آپلود کنید.
            </p>
            <div class="upload-link-input">
              <input id="thumbnail-skin-link" name="skinLink" type="url" placeholder="لینک فایل آپلود شده را اینجا وارد کنید" required>
              <button type="button" class="btn-upload-link" onclick="window.open('https://uploadkon.ir','_blank')">
                📤 رفتن به آپلود
              </button>
            </div>
          </div>
        </div>
        <div class="form-group">
          <label>آپلود ریسورس پک (اختیاری)</label>
          <div class="upload-group">
            <p style="color:#888;font-size:0.85rem;margin-bottom:5px;">
              📤 برای آپلود فایل به 
              <a href="https://uploadkon.ir" target="_blank" style="color:#ff9100;font-weight:700;">uploadkon.ir</a> 
              بروید و فایل را آپلود کنید.
            </p>
            <div class="upload-link-input">
              <input id="resource-pack-link" name="resourceLink" type="url" placeholder="لینک فایل آپلود شده را اینجا وارد کنید">
              <button type="button" class="btn-upload-link" onclick="window.open('https://uploadkon.ir','_blank')">
                📤 رفتن به آپلود
              </button>
            </div>
          </div>
        </div>
      `;
    case 'skin':
      return `
        <div class="form-group">
          <label>آپلود اسکین</label>
          <div class="upload-group">
            <p style="color:#888;font-size:0.85rem;margin-bottom:5px;">
              📤 برای آپلود فایل به 
              <a href="https://uploadkon.ir" target="_blank" style="color:#ff9100;font-weight:700;">uploadkon.ir</a> 
              بروید و فایل را آپلود کنید.
            </p>
            <div class="upload-link-input">
              <input id="skin-link" name="skinLink" type="url" placeholder="لینک فایل آپلود شده را اینجا وارد کنید" required>
              <button type="button" class="btn-upload-link" onclick="window.open('https://uploadkon.ir','_blank')">
                📤 رفتن به آپلود
              </button>
            </div>
          </div>
        </div>
      `;
    case 'banner':
      return `
        <div class="form-group">
          <label for="banner-size">سایز بنر</label>
          <select id="banner-size" name="bannerSize" required>
            <option value="standard">استاندارد (1920x1080)</option>
            <option value="square">مربعی (1080x1080)</option>
            <option value="story">استوری (1080x1920)</option>
          </select>
        </div>
        <div class="form-group">
          <label for="banner-text">متن بنر</label>
          <input id="banner-text" name="bannerText" type="text" placeholder="متنی که روی بنر میخوای" required>
        </div>
      `;
    default:
      return '';
  }
};

// ===== اضافه کردن استایل اعتبارسنجی آیدی =====
const idValidationStyle = document.createElement('style');
idValidationStyle.textContent = `
  .user-id-input {
    position: relative;
  }
  .user-id-input input {
    padding-left: 45px !important;
  }
  .user-id-input .at-sign {
    position: absolute;
    left: 15px;
    top: 50%;
    transform: translateY(-50%);
    color: #ff9100;
    font-weight: 700;
    font-size: 1.1rem;
    background: rgba(255, 111, 0, 0.1);
    padding: 4px 10px;
    border-radius: 8px;
    border: 1px solid rgba(255, 111, 0, 0.2);
    pointer-events: none;
  }
  .user-id-input .id-hint {
    font-size: 0.7rem;
    color: #666;
    margin-top: 4px;
  }
  .user-id-input .id-hint .required {
    color: #ff4444;
  }
`;
document.head.appendChild(idValidationStyle);