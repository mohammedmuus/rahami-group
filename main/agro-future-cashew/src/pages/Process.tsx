import ProcessSection from '@/components/ProcessSection';
import Header from '@/components/Header';
import Footer from '@/components/Footer';

const Process = () => {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <main className="pt-16 lg:pt-20">
        <ProcessSection />
      </main>
      <Footer />
    </div>
  );
};

export default Process;