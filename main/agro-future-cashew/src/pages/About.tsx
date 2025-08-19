import AboutSection from '@/components/AboutSection';
import Header from '@/components/Header';
import Footer from '@/components/Footer';

const About = () => {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <main className="pt-16 lg:pt-20">
        <AboutSection />
      </main>
      <Footer />
    </div>
  );
};

export default About;