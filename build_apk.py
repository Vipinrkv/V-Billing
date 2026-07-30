import os
import sys
import shutil
import subprocess
import certifi

def build_android_apk():
    print("===========================================")
    print("   Building Vishwakarma Billing APK       ")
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
    out_apk = 'Vishwakarma-Billing.apk'

    if os.path.exists(apk_src):
        shutil.copy(apk_src, out_apk)
        print("\n===========================================")
        print(f"SUCCESS! APK Generated: {os.path.abspath(out_apk)}")
        print(f"Size: {os.path.getsize(out_apk) / (1024*1024):.2f} MB")
        print("===========================================")
        return True
    else:
        print("\n[!] Gradle build failed. Check internet connection for fetching Maven dependencies or build with Android Studio.")
        return False

if __name__ == "__main__":
    build_android_apk()
