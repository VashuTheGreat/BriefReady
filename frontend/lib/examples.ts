import type { Category } from "./contract";

function example(
  key: string,
  title: string,
  category: Category,
  source: string,
) {
  return { key, title, category, source };
}
export const examples = [
  example(
    "cafe",
    "Café website",
    "website_and_web_application",
    "We need a website for our café with an online menu. We’d love a modern look and need it ASAP.\n\nPlease include a contact form. We’ll send you the photos.",
  ),
  example(
    "mobile",
    "Food delivery app",
    "mobile_application",
    "Build an Android food delivery app with live order tracking.\nDeliver within 7 days. The deadline is 30 days. Make it intuitive. Coupons are optional. No card payments. Add notifications only after consent.",
  ),
  example(
    "launch",
    "Product launch",
    "marketing_and_content_work",
    "🚀 We’re launching Café Luna.\nPlease write a launch email and three social posts. Keep it playful.",
  ),
];
