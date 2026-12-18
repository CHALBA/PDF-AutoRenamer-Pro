import os
import re
import sys
import urllib.request

try:
    from pypdf import PdfReader
except ImportError:
    print("Error: 'pypdf' library is not installed!")
    print("Please open CMD and run: pip install pypdf")
    input("\nPress Enter to exit...")
    sys.exit()

# =========================================================================
# 🔗 আপনার GitHub কন্ট্রোল এবং ডিলার লিস্টের ১০০% নির্ভুল লিংক
# =========================================================================
DOMAIN = "raw." + "github" + "usercontent.com"
BASE_URL = f"https://{DOMAIN}/CHALBA/PDF-AutoRenamer-Pro/refs/heads/main/"
STATUS_URL = BASE_URL + "status.txt"
DEALERS_URL = BASE_URL + "dealers.txt"

def check_online_access():
    """ইন্টারনেট কানেকশন এবং GitHub-এর status.txt চেক করবে"""
    try:
        req = urllib.request.Request(
            STATUS_URL, 
            headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            status_text = response.read().decode('utf-8').strip().upper()
            
        if status_text != "ON":
            print("\n" + "!"*60)
            print("ACCESS DENIED: This software has been disabled by the administrator.")
            print("Please contact the developer for access.")
            print("!"*60)
            input("\nPress Enter to exit...")
            sys.exit()
            
    except Exception as e:
        print("\n" + "!"*60)
        print("CONNECTION ERROR: Active internet connection is required to run this software!")
        print(f"Details: {e}")
        print("!"*60)
        input("\nPress Enter to exit...")
        sys.exit()

def fetch_dealer_names():
    """GitHub-এর dealers.txt থেকে লাইভ ডিলারদের তালিকা ডাউনলোড করবে"""
    try:
        req = urllib.request.Request(
            DEALERS_URL, 
            headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            raw_data = response.read().decode('utf-8')
            names = [line.strip() for line in raw_data.splitlines() if line.strip()]
            return names
    except Exception as e:
        print(f"\nError loading dealer list from server: {e}")
        input("\nPress Enter to exit...")
        sys.exit()

def normalize_text(text):
    if not text: return ""
    # Keeps only lowercase alphanumeric characters for better matching
    return re.sub(r'[^a-z0-9]', '', str(text).lower())

def start_renaming(path, names_list, extra_info=""):
    path = path.strip('"').strip("'").strip()
    if os.path.isfile(path): path = os.path.dirname(path)
    if not os.path.exists(path):
        print(f"Error: The specified folder path was not found!")
        return

    print(f"\nProcessing files... Please wait.\n")
    files = [f for f in os.listdir(path) if f.lower().endswith('.pdf')]
    if not files:
        print("No PDF files found in the directory.")
        return

    # Sort names by length (descending) to avoid partial matches
    sorted_names = sorted(names_list, key=len, reverse=True)
    normalized_targets = [(normalize_text(n), n) for n in sorted_names]

    success_count = 0
    fail_count = 0

    for filename in files:
        file_full_path = os.path.join(path, filename)
        try:
            reader = PdfReader(file_full_path)
            # Extracts text from the first page
            content = reader.pages[0].extract_text()
            if not content:
                print(f"Skipped: Could not read text from {filename}")
                fail_count += 1
                continue
            
            clean_content = normalize_text(content)
            found_original_name = None
            
            # Check for a match in the customer list
            for clean_target, original_name in normalized_targets:
                if clean_target in clean_content:
                    found_original_name = original_name
                    break
            
            if found_original_name:
                # Remove invalid characters for Windows filenames
                clean_filename_part = re.sub(r'[\\/*?:"<>|]', "", found_original_name)
                
                # Append extra info if provided
                if extra_info.strip():
                    new_filename = f"{clean_filename_part} {extra_info.strip()}.pdf"
                else:
                    new_filename = f"{clean_filename_part}.pdf"
                
                new_full_path = os.path.join(path, new_filename)
                
                # Handle duplicate filenames in the same folder
                count = 1
                base_name_only = os.path.splitext(new_filename)[0]
                while os.path.exists(new_full_path):
                    new_full_path = os.path.join(path, f"{base_name_only}_{count}.pdf")
                    count += 1
                
                os.rename(file_full_path, new_full_path)
                print(f"Success: {filename} -> {os.path.basename(new_full_path)}")
                success_count += 1
            else:
                print(f"Not Matched: No name from list found inside {filename}")
                fail_count += 1

        except Exception as e:
            print(f"Error processing {filename}: {e}")
            fail_count += 1

    print("\n" + "-"*30)
    print(f"TASK COMPLETED")
    print(f"Successfully Renamed: {success_count}")
    print(f"Failed or Not Matched: {fail_count}")
    print("-"*30)

if __name__ == "__main__":
    try:
        print("Connecting to server... Please wait.")
        # 🔒 ১. প্রথমে অনলাইন পারমিশন চেক করা হচ্ছে
        check_online_access()
        
        # 📥 ২. সার্ভার থেকে লাইভ ডিলার লিস্ট লোড করা হচ্ছে
        target_names = fetch_dealer_names()
        print(f"Connected! Loaded {len(target_names)} active dealers.\n")

        while True:
            # প্রতিটি কাজের আগেও স্ট্যাটাস চেক করবে
            check_online_access()
            
            print("="*60)
            pdf_folder = input("1. Enter PDF Folder Path (or press Enter to Exit): ")
            if not pdf_folder.strip():
                print("Exiting application. Goodbye!")
                break
                
            extra = input("2. Enter suffix to add to name (e.g., March-2026) or press Enter to skip: ")
            
            # প্রতিবার নতুন ডিলার লিস্ট রিফ্রেশ করে রিনেম শুরু করবে
            target_names = fetch_dealer_names()
            start_renaming(pdf_folder, target_names, extra)
            
    except Exception as e:
        print(f"\nUnexpected Error: {e}")
        input("\nPress Enter to exit...")
