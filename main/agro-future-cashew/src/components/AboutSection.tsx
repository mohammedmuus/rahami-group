import { useEffect, useRef, useState } from 'react';
import { Card } from '@/components/ui/card';
import { Leaf, Users, Globe, Award, ArrowRight } from 'lucide-react';

const AboutSection = () => {
  const [isVisible, setIsVisible] = useState(false);
  const sectionRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
        }
      },
      { threshold: 0.2 }
    );

    if (sectionRef.current) {
      observer.observe(sectionRef.current);
    }

    return () => observer.disconnect();
  }, []);

  const features = [
    {
      icon: <Leaf className="w-8 h-8" />,
      title: "Sustainable Farming",
      description: "Our certified organic cashew farms use environmentally friendly practices that preserve soil health and biodiversity."
    },
    {
      icon: <Users className="w-8 h-8" />,
      title: "Community Partnership",
      description: "We work directly with over 500 local farmers, providing fair trade opportunities and supporting rural communities."
    },
    {
      icon: <Globe className="w-8 h-8" />,
      title: "Global Reach",
      description: "Our premium cashew products reach markets across 15+ countries, meeting international quality standards."
    },
    {
      icon: <Award className="w-8 h-8" />,
      title: "Quality Assurance",
      description: "Every batch undergoes rigorous quality testing to ensure only the finest cashews reach our customers."
    }
  ];

  return (
    <section id="about" ref={sectionRef} className="py-20 lg:py-32 relative">
      <div className="container mx-auto px-4">
        <div className="grid lg:grid-cols-2 gap-16 items-center">
          {/* Left - Image Grid */}
          <div className={`space-y-6 ${isVisible ? 'animate-slide-in-left' : 'opacity-0'}`}>
            <div className="grid grid-cols-2 gap-6">
              <div className="space-y-6">
                <img 
                  src="/lovable-uploads/60b0238f-fb9d-4a5b-b78f-17a40da632e3.png"
                  alt="Our team in the field"
                  className="w-full h-48 object-cover rounded-xl shadow-green"
                />
                <img 
                  src="/lovable-uploads/14ebb3de-31e3-45df-be45-b8ac9497d1cf.png"
                  alt="Cashew processing"
                  className="w-full h-64 object-cover rounded-xl shadow-green"
                />
              </div>
              <div className="space-y-6 mt-12">
                <img 
                  src="/lovable-uploads/92f5c712-603c-4f0b-94c1-a73dd3570b87.png"
                  alt="Cashew orchards"
                  className="w-full h-64 object-cover rounded-xl shadow-green"
                />
                <img 
                  src="/lovable-uploads/ccc48633-7c6a-4392-b7a1-8fbe0ded8e4b.png"
                  alt="Processing facility"
                  className="w-full h-48 object-cover rounded-xl shadow-green"
                />
              </div>
            </div>
          </div>

          {/* Right - Content */}
          <div className={`space-y-8 ${isVisible ? 'animate-slide-in-right' : 'opacity-0'}`}>
            <div className="space-y-4">
              <div className="inline-flex items-center px-4 py-2 bg-primary/10 rounded-full text-primary text-sm font-medium">
                <Leaf className="w-4 h-4 mr-2" />
                About CashewCorp
              </div>
              
              <h2 className="text-3xl lg:text-4xl font-bold text-foreground">
                Connecting Farmers to 
                <span className="bg-gradient-to-r from-primary to-primary-light bg-clip-text text-transparent">
                  {' '}Global Markets
                </span>
              </h2>
              
              <p className="text-lg text-muted-foreground">
                For over 25 years, we've been pioneering sustainable cashew production that benefits 
                both local communities and international markets. Our integrated approach combines 
                traditional farming wisdom with modern processing techniques.
              </p>
            </div>

            {/* Features Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              {features.map((feature, index) => (
                <Card 
                  key={index}
                  className={`p-6 gradient-card hover:shadow-green transition-all duration-300 hover:-translate-y-1 ${
                    isVisible ? 'animate-scale-in' : 'opacity-0'
                  }`}
                  style={{ animationDelay: `${index * 0.1}s` }}
                >
                  <div className="space-y-3">
                    <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center text-primary">
                      {feature.icon}
                    </div>
                    <h3 className="text-lg font-semibold text-foreground">{feature.title}</h3>
                    <p className="text-sm text-muted-foreground">{feature.description}</p>
                  </div>
                </Card>
              ))}
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-8 pt-8 border-t border-border">
              <div className="text-center">
                <div className="text-2xl lg:text-3xl font-bold text-foreground">500+</div>
                <div className="text-sm text-muted-foreground">Partner Farmers</div>
              </div>
              <div className="text-center">
                <div className="text-2xl lg:text-3xl font-bold text-foreground">25+</div>
                <div className="text-sm text-muted-foreground">Years Experience</div>
              </div>
              <div className="text-center">
                <div className="text-2xl lg:text-3xl font-bold text-foreground">15+</div>
                <div className="text-sm text-muted-foreground">Export Countries</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default AboutSection;