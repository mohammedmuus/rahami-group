import ProductsSection from '@/components/ProductsSection';
import Header from '@/components/Header';
import Footer from '@/components/Footer';

const Products = () => {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <main className="pt-16 lg:pt-20">
        <ProductsSection />
      </main>
      <Footer />
    </div>
  );
};

export default Products;