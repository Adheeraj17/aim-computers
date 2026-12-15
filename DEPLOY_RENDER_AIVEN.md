# Deploy AIM COMPUTERS 24/7 on Render + Aiven Free MySQL (No Railway)

Follow these 4 steps to publish your website permanently with a fixed URL (`https://aim-computers.onrender.com`) that works anytime, connected to a free cloud MySQL database you can view in **MySQL Workbench**.

---

## Step 1: Create a Free MySQL Database on Aiven
1. Sign up (free, no credit card needed) at **https://aiven.io**.
2. Click **Create service** -> choose **MySQL** -> choose the **Free** plan -> click **Create service**.
3. Once status turns **Running**, copy the **Service URI** (it looks like `mysql://avnadmin:YOUR_PASSWORD@mysql-xxxx.aivencloud.com:12345/defaultdb?ssl-mode=REQUIRED`).

### Connect MySQL Workbench to Aiven
1. Open **MySQL Workbench** -> click **`+`** next to **MySQL Connections**.
2. Enter the values shown on your Aiven **Overview** page:
   - **Connection Name:** `AIM Computers (Aiven)`
   - **Hostname:** `mysql-xxxx.aivencloud.com`
   - **Port:** your Aiven port (e.g. `12345`)
   - **Username:** `avnadmin`
   - **Default Schema:** `defaultdb`
   - **Password:** click **Store in Vault...** and paste your Aiven password.
3. On the **SSL** tab in Workbench, set **Use SSL** to **`Require`**, then click **Test Connection** -> **OK**.

---

## Step 2: Push This Folder to GitHub
1. Create a new empty repository on **https://github.com/new** (e.g., `aim-computers`).
2. Run these commands in PowerShell inside `C:\Users\amktn\.gemini\antigravity\scratch\aim-computers`:
   ```powershell
   git branch -M main
   git remote add origin https://github.com/<YOUR_USERNAME>/aim-computers.git
   git push -u origin main
   ```

---

## Step 3: Deploy 24/7 on Render
1. Sign in at **https://render.com** with your GitHub account.
2. Click **New +** -> **Blueprint** (or **Web Service**) and select your `aim-computers` repository.
   *(Render automatically reads `render.yaml` for the Python build & Gunicorn start command.)*
3. When prompted for **`MYSQL_URL`**, paste the **Aiven Service URI** you copied in Step 1.
4. Click **Deploy**. Once finished, Render gives you a permanent 24/7 URL such as `https://aim-computers.onrender.com`.

---

## Step 4: Verify & Query in MySQL Workbench
1. Open your Render URL and submit a registration or contact inquiry.
2. In **MySQL Workbench**, open **`AIM Computers (Aiven)`** and run:
   ```sql
   USE defaultdb;
   SELECT * FROM registrations ORDER BY registered_at DESC;
   SELECT * FROM contact_messages ORDER BY created_at DESC;
   ```
