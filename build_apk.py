import os
import sys
import shutil
import subprocess
import certifi

def build_android_apk():
    print("===========================================")
    print("        Building V-Billing APK             ")
    print("===========================================")

    # Fix system SSL certificate bundle paths for Windows
    ca_path = certifi.where()
    for ca_var in ['CURL_CA_BUNDLE', 'REQUESTS_CA_BUNDLE', 'SSL_CERT_FILE']:
        val = os.environ.get(ca_var)
        if val and not os.path.exists(val):
            os.environ[ca_var] = ca_path

    # Set Android SDK and Java Environment
    android_sdk = r'C:\Users\Vipin\AppData\Local\Android\Sdk'
    java_home = r'C:\Program Files\Java\jdk-19'

    if os.path.exists(android_sdk):
        os.environ['ANDROID_HOME'] = android_sdk
        os.environ['ANDROID_SDK_ROOT'] = android_sdk
        print(f"Using Android SDK: {android_sdk}")

    if os.path.exists(java_home):
        os.environ['JAVA_HOME'] = java_home
        print(f"Using Java JDK: {java_home}")

    gradle_bin = os.path.abspath('gradle-8.2/bin/gradle.bat')
    if not os.path.exists(gradle_bin):
        print("Error: Gradle binary not found.")
        return False

    print("\n[*] Compiling Android APK with Gradle...")
    res = subprocess.run([gradle_bin, 'assembleDebug', '--no-daemon'], cwd='android_app')

    apk_src = os.path.join('android_app', 'app', 'build', 'outputs', 'apk', 'debug', 'app-debug.apk')
    orig_apk = 'Vishwakarma-Billing.apk'
    backup_apk = 'Vishwakarma-Billing-Original.apk'
    universal_apk = 'Vishwakarma-Billing-Universal.apk'
    v_billing_apk = 'V-Billing.apk'

    if os.path.exists(orig_apk) and not os.path.exists(backup_apk):
        shutil.copy(orig_apk, backup_apk)
        print(f"[*] Backed up original APK to: {backup_apk}")

    if os.path.exists(apk_src):
        shutil.copy(apk_src, universal_apk)
        shutil.copy(apk_src, orig_apk)
        shutil.copy(apk_src, v_billing_apk)
        print("\n===========================================")
        print(f"SUCCESS! Universal APK Created: {os.path.abspath(universal_apk)}")
        print(f"Updated Main APK: {os.path.abspath(orig_apk)}")
        print(f"Updated V-Billing APK: {os.path.abspath(v_billing_apk)}")
        print(f"Size: {os.path.getsize(universal_apk) / (1024*1024):.2f} MB")
        print("===========================================")
        return True
    else:
        print("\n[!] Gradle build failed. Check internet connection for fetching Maven dependencies or build with Android Studio.")
        return False

if __name__ == "__main__":
    build_android_apk()
