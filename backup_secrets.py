#!/usr/bin/env python3
import os
import zipfile
import shutil
from datetime import datetime

HOME = os.path.expanduser("~")
BRAIN_DIR = os.path.join(HOME, ".connect-ai-brain")
BACKUP_PATH = os.path.join(HOME, "connect_ai_secrets_backup.zip")

def main():
    if not os.path.exists(BRAIN_DIR):
        print(f"❌ Connect AI 두뇌 폴더({BRAIN_DIR})를 찾을 수 없습니다.")
        return

    print("🔍 백업 대상 보안 설정 및 키 파일 검색 중...")
    
    # Git-ignored secrets and API configurations
    targets = []
    
    # 1. config.md files (secret keys for each agent)
    agents_dir = os.path.join(BRAIN_DIR, "_company", "_agents")
    if os.path.exists(agents_dir):
        for agent in os.listdir(agents_dir):
            agent_path = os.path.join(agents_dir, agent)
            if os.path.isdir(agent_path):
                config_file = os.path.join(agent_path, "config.md")
                if os.path.exists(config_file):
                    targets.append(config_file)
                
                # 2. tools/*.json files (which store API keys, telegram tokens, calendar configs, etc.)
                tools_dir = os.path.join(agent_path, "tools")
                if os.path.exists(tools_dir):
                    for tool_file in os.listdir(tools_dir):
                        if tool_file.endswith(".json"):
                            targets.append(os.path.join(tools_dir, tool_file))

    # 3. Root company state
    company_state = os.path.join(BRAIN_DIR, "company_state.json")
    if os.path.exists(company_state):
        targets.append(company_state)
        
    if not targets:
        print("⚠️ 백업할 보안 설정 파일이 존재하지 않습니다.")
        return

    print(f"📦 총 {len(targets)}개의 보안 파일을 압축합니다...")
    
    try:
        with zipfile.ZipFile(BACKUP_PATH, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in targets:
                # Store files relative to ~/.connect-ai-brain/
                arcname = os.path.relpath(file_path, BRAIN_DIR)
                zipf.write(file_path, arcname)
                print(f"  ✓ {arcname}")
                
        print("\n==============================================")
        print(f"✅ 백업 성공! 파일이 생성되었습니다.")
        print(f"📂 백업 경로: {BACKUP_PATH}")
        print("💡 중요: 이 백업 파일은 절대 GitHub 등 퍼블릭 공간에 올리지 마세요!")
        print("==============================================")
    except Exception as e:
        print(f"❌ 백업 실패: {e}")

if __name__ == "__main__":
    main()
