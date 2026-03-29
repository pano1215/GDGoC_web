/**
 * Shared constants and environment variables for all Edge Functions
 *
 * Usage in any function:
 * import { SUPABASE_URL, SUPABASE_ANON_KEY, API_CONFIG } from "_shared/constants.ts";
 */

// Supabase Configuration
export const SUPABASE_URL = Deno.env.get("SUPABASE_URL") ?? "";
export const SUPABASE_ANON_KEY = Deno.env.get("SUPABASE_ANON_KEY") ?? "";
export const SUPABASE_SERVICE_ROLE_KEY =
  Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "";

// API Configuration
export const API_CONFIG = {
  corsHeaders: {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers":
      "authorization, x-client-info, apikey, content-type",
  },
  timeout: 30000, // 30 seconds
  maxRetries: 3,
} as const;

// Response Headers
export const CORS_HEADERS = API_CONFIG.corsHeaders;

export const JSON_HEADERS = {
  "Content-Type": "application/json",
  ...CORS_HEADERS,
} as const;

// Custom Environment Variables
// Add your own constants here
export const APP_CONFIG = {
  version: "1.0.0",
  environment: Deno.env.get("ENVIRONMENT") ?? "development",
  logLevel: Deno.env.get("LOG_LEVEL") ?? "info",
} as const;

// Helper function to validate required environment variables
export function validateEnv(requiredVars: string[]): void {
  const missing = requiredVars.filter((varName) => !Deno.env.get(varName));
  if (missing.length > 0) {
    throw new Error(
      `Missing required environment variables: ${missing.join(", ")}`,
    );
  }
}

export const OPENSEARCH_URL = "https://search-gdgwebtest-fzfnuyypet3fus74o4tqmwiaym.aos.ap-northeast-2.on.aws";
export const OPENSEARCH_ID = "happy";
export const OPENSEARCH_PW = "ehrflq7979@Q";

