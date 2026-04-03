from django.core.management.base import BaseCommand
import os, json
from django.conf import settings

class Command(BaseCommand):
    help = 'Sanitize session IDs in chat_history/rgukt_history.json'

    def handle(self, *args, **options):
        storage_dir = os.path.join(settings.BASE_DIR, 'chat_history')
        filepath = os.path.join(storage_dir, 'rgukt_history.json')
        if not os.path.exists(filepath):
            self.stdout.write('No history file found')
            return
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            self.stderr.write(f'Failed to read file: {e}')
            return
        if not isinstance(data, list) or len(data) == 0:
            self.stdout.write('History file empty or not a list; nothing to do')
            return
        changed = False
        now = int(os.path.getmtime(filepath) * 1000) or int(__import__('time').time() * 1000)
        out = []
        for i, s in enumerate(data):
            if isinstance(s, dict) and 'id' in s:
                id_str = str(s.get('id') or '')
                try:
                    n = int(id_str)
                    if n <= 0:
                        raise ValueError()
                    out.append({**s, 'id': str(n)})
                except Exception:
                    changed = True
                    out.append({**s, 'id': str(now + i)})
            else:
                out.append(s)
        if changed:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(out, f, ensure_ascii=False, indent=2)
                self.stdout.write('Sanitized history file')
            except Exception as e:
                self.stderr.write(f'Failed to write file: {e}')
        else:
            self.stdout.write('No changes required')
