import io
import json
import os
import runpy
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError


launcher = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'or-launch'))
scope = launcher['main'].__globals__
KEY = 'fake-openrouter-key'
MODEL = 'anthropic/claude-test'


class OpenRouterLauncherTest(unittest.TestCase):
    def test_environment_key_precedes_keyring(self):
        with patch.dict(os.environ, {'OPENROUTER_API_KEY': KEY}, clear=True), patch('subprocess.run') as run:
            self.assertEqual(launcher['load_key'](), KEY)
        run.assert_not_called()

    def test_reuses_or_codex_keyring_entry(self):
        with patch.dict(os.environ, clear=True), patch('shutil.which', return_value='secret-tool'), \
             patch('subprocess.run', return_value=subprocess.CompletedProcess([], 0, KEY + '\n')) as run:
            self.assertEqual(launcher['load_key'](), KEY)
        self.assertEqual(run.call_args.args[0],
                         ['secret-tool', 'lookup', 'application', 'openrouter-codex', 'account', 'default'])

    def test_shows_account_balance_or_remaining_key_budget(self):
        with patch.dict(scope, {'api_data': lambda path, key: {'total_credits': '10', 'total_usage': '3.2'}}):
            self.assertEqual(launcher['read_balance'](KEY), 'Credito OpenRouter: $6.80 USD')

        def limited_key(path, key):
            if path == 'credits':
                raise URLError('not allowed')
            self.assertEqual(path, 'key')
            return {'limit_remaining': '1.01'}

        with patch.dict(scope, {'api_data': limited_key}):
            self.assertEqual(launcher['read_balance'](KEY), 'Limite residuo della chiave OpenRouter: $1.01 USD')

    def test_requests_key_scoped_text_catalog_and_formats_prices(self):
        catalog = b'''{"data":[
            {"id":"other/vision","supported_parameters":[],"pricing":{}},
            {"id":"anthropic/claude-test","supported_parameters":["tools"],
             "pricing":{"prompt":"0.0000025","completion":"0.00001"}},
            {"id":"anthropic/claude-test:batch","supported_parameters":["tools"]},
            {"id":"aaa/zero-price","supported_parameters":["tools"],
             "pricing":{"prompt":"0","completion":"0"}},
            {"id":"other/request-fee","supported_parameters":["tools"],
             "pricing":{"prompt":"0","completion":"0","request":"0.001"}},
            {"id":"other/cheap-input","supported_parameters":["tools"],
             "pricing":{"prompt":"0.000001","completion":"0.000020"}},
            {"id":"other/cheap-total","supported_parameters":["tools"],
             "pricing":{"prompt":"0.000003","completion":"0.000001"}},
            {"id":"openrouter/free","pricing":{"prompt":"0","completion":"0"}},
            {"id":"openrouter/auto","pricing":{"prompt":"-1","completion":"-1"}}
        ]}'''
        with patch('urllib.request.urlopen', return_value=io.BytesIO(catalog)) as urlopen:
            models = launcher['model_choices'](launcher['read_models'](KEY))
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, 'https://openrouter.ai/api/v1/models/user?output_modalities=text')
        self.assertEqual(req.unredirected_hdrs['Authorization'], f'Bearer {KEY}')
        self.assertEqual(list(models), ['openrouter/free', 'aaa/zero-price', 'other/request-fee',
                                        'other/cheap-total', MODEL, 'other/cheap-input', 'openrouter/auto'])
        self.assertTrue(models['openrouter/free'].startswith('FREE '))
        self.assertTrue(models['aaa/zero-price'].startswith('FREE '))
        self.assertFalse(models['other/request-fee'].startswith('FREE '))
        self.assertFalse(models[MODEL].startswith('FREE '))
        self.assertIn('$2.5', models[MODEL])
        self.assertIn('$10', models[MODEL])
        self.assertIn('variabile', models['openrouter/auto'])

    def test_menu_prints_balance_and_chooses_model_before_harness(self):
        output = io.StringIO()
        calls = []

        def select(options, prompt, *args):
            self.assertIn('Credito di prova', output.getvalue())
            calls.append(prompt)
            if prompt == 'Scegli modello OpenRouter':
                self.assertIn('--preview-window=down,5,wrap', args)
                self.assertIn('--with-nth=1', args)
                self.assertIn('--bind=ctrl-f:change-query(^FREE),ctrl-u:clear-query', args)
                self.assertIn('\t', options[MODEL])
            return next(iter(options))

        def launch(client, model, args, key):
            calls.append((client, model, args, key))

        with patch.dict(scope, {'load_key': lambda: KEY, 'read_balance': lambda key: 'Credito di prova',
                                'read_models': lambda key: {MODEL: {'id': MODEL}}, 'choose': select,
                                'launch': launch}), patch('sys.argv', ['or-launch']), \
             patch('shutil.get_terminal_size', return_value=os.terminal_size((32, 30))), redirect_stdout(output):
            launcher['main']()
        self.assertEqual(calls, ['Scegli modello OpenRouter', 'Scegli harness', ('claude', {'id': MODEL}, [], KEY)])

    def test_each_client_receives_exact_model_and_key_in_environment(self):
        starts = {
            'claude': ['claude', '--model', MODEL],
            'pi': ['pi', '--provider', 'openrouter', '--model', MODEL],
            'opencode': ['opencode', '--model', f'openrouter/{MODEL}'],
        }
        for client, start in starts.items():
            with self.subTest(client=client), patch('os.execvpe') as run:
                launcher['launch'](client, {'id': MODEL}, ['--version'], KEY)
                executable, args, env = run.call_args.args
                self.assertEqual(executable, client)
                self.assertEqual(args[:len(start)], start)
                self.assertEqual(args[-1], '--version')
                self.assertEqual(env['OPENROUTER_API_KEY'], KEY)
                self.assertFalse(any(KEY in arg for arg in args))
                if client == 'claude':
                    self.assertEqual(env['ANTHROPIC_AUTH_TOKEN'], KEY)
                    self.assertEqual(env['ANTHROPIC_BASE_URL'], 'https://openrouter.ai/api')

    def test_codex_uses_temporary_catalog_with_selected_model_metadata(self):
        model = {'id': MODEL, 'context_length': 131072, 'reasoning': {'supported_efforts': ['low', 'high'],
                                                                      'default_effort': 'high'}}
        template = {'slug': 'gpt-test', 'context_window': 4096}
        files = []

        def codex(args, env):
            self.assertEqual(args[:3], ['codex', '-m', MODEL])
            self.assertEqual(env['OPENROUTER_API_KEY'], KEY)
            self.assertFalse(any(KEY in arg for arg in args))
            self.assertIn('https://openrouter.ai/api/v1', ' '.join(args))
            setting = next(arg for arg in args if arg.startswith('model_catalog_json='))
            path = Path(json.loads(setting.split('=', 1)[1]))
            files.append(path)
            entry, = json.loads(path.read_text())['models']
            self.assertEqual(entry['slug'], MODEL)
            self.assertEqual(entry['context_window'], 131072)
            self.assertEqual(entry['default_reasoning_level'], 'high')
            return 17

        with patch('subprocess.check_output', return_value=json.dumps({'models': [template]})) as catalog, \
             patch('subprocess.call', side_effect=codex), self.assertRaises(SystemExit) as stopped:
            launcher['launch']('codex', model, ['--version'], KEY)
        self.assertEqual(stopped.exception.code, 17)
        catalog.assert_called_once_with(['codex', 'debug', 'models', '--bundled'], text=True)
        self.assertFalse(files[0].exists())


if __name__ == '__main__':
    unittest.main()
