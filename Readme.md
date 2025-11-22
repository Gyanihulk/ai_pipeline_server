du -sh ~/.cache/huggingface/hub/models--* | sort -h

du -sh ~/.cache/huggingface/* | sort -h


du -sh ~/.cache/huggingface

rm -rf ~/.cache/huggingface/*

python3 -m venv venv
source venv/bin/activate

uvicorn main:app --reload
