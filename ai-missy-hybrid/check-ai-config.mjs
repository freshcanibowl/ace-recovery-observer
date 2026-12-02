// AI publishing check. Prints presence only, never configuration values.
import { loadEnv } from 'vite';
const env = { ...loadEnv('production', process.cwd(), ''), ...process.env };
const names = ['VITE_FIREBASE_API_KEY', 'VITE_FIREBASE_APP_ID',
  'VITE_FIREBASE_PROJECT_ID', 'VITE_RECAPTCHA_ENTERPRISE_SITE_KEY'];
let ok = true;
for (const name of names) {
  const value = (env[name] || '').trim();
  const present = !!value && !/^(your[-_ ]|replace|placeholder|<)/i.test(value);
  console.log(name + '=' + (present ? 'SET' : 'MISSING_OR_PLACEHOLDER'));
  ok &&= present;
}
const projectMatches = env.VITE_FIREBASE_PROJECT_ID === 'ai-missy-elderly-care-hybrid';
console.log('PROJECT_ID_MATCH=' + projectMatches);
ok &&= projectMatches;
const debugOff = env.VITE_APPCHECK_LOCAL_DEBUG !== 'true';
console.log('LOCAL_DEBUG_OFF=' + debugOff);
ok &&= debugOff;
console.log('AI_CONFIG_GATE=' + (ok ? 'PASS' : 'FAIL'));
console.log('RUNTIME_GATE=NOT_TESTED');
process.exitCode = ok ? 0 : 1;
