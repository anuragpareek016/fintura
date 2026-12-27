import { createClient } from '@supabase/supabase-js';

// Placeholder fallback lets CI builds prerender without real credentials.
// Real deployments must set both env vars; auth calls fail against the placeholder.
const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || 'https://ci-placeholder.supabase.co';
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || 'ci-placeholder-not-a-real-key';

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
