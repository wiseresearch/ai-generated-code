import { ProductCatalog } from "@/components/catalog/ProductCatalog";
import { CategoryGrid } from "@/components/home/redacted";
import { DailyInspirationSection } from "@/components/home/redacted";
import { Features } from "@/components/home/redacted";
import { Hero } from "@/components/home/redacted";
import { Newsletter } from "@/components/home/redacted";
import { getAllProducts } from "@/lib/products";

export default async function HomePage() {
  const products = await getAllProducts();

  return (
    <>
      <Hero />
      <ProductCatalog
        products={products}
        title="Our handcrafted collection"
        subtitle="Search and filter candles, incense holders, and diffusers made in small batches."
      />
      <CategoryGrid />
      <DailyInspirationSection />
      <Features />
      <Newsletter />
    </>
  );
}
