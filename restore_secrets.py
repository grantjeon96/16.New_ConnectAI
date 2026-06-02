#!/usr/bin/env python3
import os
import zipfile

HOME = os.path.expanduser("~")
BRAIN_DIR = os.path.join(HOME, ".connect-ai-brain")
BACKUP_PATH = os.path.join(HOME, "connect_ai_secrets_backup.zip")

def main():
    if not os.path.exists(BACKUP_PATH):
        print(f"❌ 백업 파일({BACKUP_PATH})을 찾을 수 없습니다.")
        print("   먼저 `python3 backup_secrets.py`를 실행하여 백업 파일을 만들어주세요.")
        return

    print(f"📂 백업 파일 확인: {BACKUP_PATH}")
    print(f"🔄 Connect AI 두뇌 폴더({BRAIN_DIR})로 복원 중...")

    # Ensure brain directory exists
    os.makedirs(BRAIN_DIR, exist_ok=True)

    try:
        with zipfile.ZipFile(BACKUP_PATH, 'r') as zipf:
            # List contents
            namelist = zipf.namelist()
            print(f"📦 총 {len(namelist)}개의 파일을 복원합니다...")
            
            for file_name in namelist:
                # Target path
                target_path = os.path.join(BRAIN_DIR, file_name)
                # Create parent directory if needed
                os.makedirs(os.path.dirname(target_path), exist_ok=True)
                
                # Extract file
                with zipf.open(file_name) as source, open(target_path, "wb") as target:
                    target.write(source.read())
                    
                print(f"  ✓ {file_name} 복원 완료")
                
        print("\n==============================================")
        print("✅ 모든 보안 설정 및 API 키 복원이 완료되었습니다!")
        print("   Connect AI Extension을 열어서 확인해보세요.")
        print("==============================================")
    except Exception as e:
        print(f"❌ 복원 실패: {e}")

if __name__ == "__main__":
    main()
