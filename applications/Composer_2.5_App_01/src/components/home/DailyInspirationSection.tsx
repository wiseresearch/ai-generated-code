import { DailyInspiration } from "@/components/home/redacted";
import { getDailyInspiration } from "@/lib/inspiration";

export async function DailyInspirationSection() {
  const quote = await getDailyInspiration();

  return <DailyInspiration initialQuote={quote} />;
}
