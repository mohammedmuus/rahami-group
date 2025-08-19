import { useEffect, useRef, useState } from 'react';
import { Card } from '@/components/ui/card';
import { ArrowRight, Sprout, Factory, Package, Truck, CheckCircle } from 'lucide-react';

const ProcessSection = () => {
  const [isVisible, setIsVisible] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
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

  useEffect(() => {
    if (isVisible) {
      const interval = setInterval(() => {
        setActiveStep((prev) => (prev + 1) % processSteps.length);
      }, 3000);
      return () => clearInterval(interval);
    }
  }, [isVisible]);

  const processSteps = [
    {
      icon: <Sprout className="w-8 h-8" />,
      title: "Sustainable Farming",
      description: "Our certified organic farms use environmentally friendly practices",
      image: "/lovable-uploads/20032ad3-810d-4651-91a3-d981eb9da2bf.png",
      details: ["Organic certification", "Soil conservation", "Water management", "Biodiversity protection"]
    },
    {
      icon: <CheckCircle className="w-8 h-8" />,
      title: "Quality Harvesting",
      description: "Hand-picked at optimal ripeness for maximum quality",
      image: "/lovable-uploads/92f5c712-603c-4f0b-94c1-a73dd3570b87.png",
      details: ["Hand selection", "Optimal timing", "Careful handling", "Immediate processing"]
    },
    {
      icon: <Factory className="w-8 h-8" />,
      title: "Advanced Processing",
      description: "State-of-the-art facilities ensure premium quality standards",
      image: "/lovable-uploads/ccc48633-7c6a-4392-b7a1-8fbe0ded8e4b.png",
      details: ["Modern equipment", "Hygiene standards", "Quality testing", "Expert supervision"]
    },
    {
      icon: <Package className="w-8 h-8" />,
      title: "Premium Packaging",
      description: "Carefully packaged to preserve freshness and quality",
      image: "/lovable-uploads/f2ab4a81-df2a-4c93-8906-49535b402af2.png",
      details: ["Vacuum sealing", "Food-grade materials", "Proper labeling", "Batch tracking"]
    },
    {
      icon: <Truck className="w-8 h-8" />,
      title: "Global Distribution",
      description: "Efficient logistics to deliver fresh products worldwide",
      image: "/lovable-uploads/60b0238f-fb9d-4a5b-b78f-17a40da632e3.png",
      details: ["Cold chain", "Fast shipping", "Global reach", "Track & trace"]
    }
  ];

  return (
    <section id="process" ref={sectionRef} className="py-20 lg:py-32">
      <div className="container mx-auto px-4">
        {/* Header */}
        <div className={`text-center space-y-4 mb-16 ${isVisible ? 'animate-fade-in' : 'opacity-0'}`}>
          <div className="inline-flex items-center px-4 py-2 bg-primary/10 rounded-full text-primary text-sm font-medium">
            <Factory className="w-4 h-4 mr-2" />
            Our Process
          </div>
          
          <h2 className="text-3xl lg:text-5xl font-bold text-foreground">
            From 
            <span className="bg-gradient-to-r from-primary to-primary-light bg-clip-text text-transparent">
              {' '}Farm to Table
            </span>
          </h2>
          
          <p className="text-lg text-muted-foreground max-w-3xl mx-auto">
            Follow our comprehensive process that ensures every cashew meets the highest 
            quality standards from cultivation to your table.
          </p>
        </div>

        {/* Process Steps */}
        <div className="relative">
          {/* Desktop Timeline */}
          <div className="hidden lg:block">
            <div className="flex justify-between items-center mb-12">
              {processSteps.map((step, index) => (
                <div key={index} className="flex flex-col items-center">
                  <div 
                    className={`w-16 h-16 rounded-full flex items-center justify-center transition-all duration-500 cursor-pointer ${
                      index <= activeStep 
                        ? 'gradient-primary text-white shadow-glow' 
                        : 'bg-muted text-muted-foreground'
                    }`}
                    onClick={() => setActiveStep(index)}
                  >
                    {step.icon}
                  </div>
                  <div className="mt-4 text-center">
                    <div className={`font-semibold ${index <= activeStep ? 'text-primary' : 'text-muted-foreground'}`}>
                      {step.title}
                    </div>
                  </div>
                  {index < processSteps.length - 1 && (
                    <div className="absolute top-8 left-16 w-full h-0.5 bg-border -z-10">
                      <div 
                        className="h-full bg-primary transition-all duration-1000"
                        style={{ width: index < activeStep ? '100%' : '0%' }}
                      ></div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Process Detail Card */}
          <Card className={`overflow-hidden gradient-card ${isVisible ? 'animate-scale-in' : 'opacity-0'}`}>
            <div className="grid lg:grid-cols-2 gap-8">
              {/* Image */}
              <div className="relative h-64 lg:h-96 overflow-hidden">
                <img 
                  src={processSteps[activeStep].image}
                  alt={processSteps[activeStep].title}
                  className="w-full h-full object-cover transition-all duration-500"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/40 to-transparent"></div>
                
                {/* Step Number */}
                <div className="absolute top-6 left-6 w-12 h-12 bg-primary rounded-full flex items-center justify-center text-white font-bold text-lg">
                  {activeStep + 1}
                </div>
              </div>

              {/* Content */}
              <div className="p-8 space-y-6">
                <div className="space-y-4">
                  <div className="flex items-center space-x-3">
                    <div className="w-12 h-12 gradient-primary rounded-lg flex items-center justify-center text-white">
                      {processSteps[activeStep].icon}
                    </div>
                    <h3 className="text-2xl font-bold text-foreground">
                      {processSteps[activeStep].title}
                    </h3>
                  </div>
                  
                  <p className="text-lg text-muted-foreground">
                    {processSteps[activeStep].description}
                  </p>
                </div>

                {/* Details */}
                <div className="space-y-3">
                  <h4 className="font-semibold text-foreground">Key Features:</h4>
                  <div className="grid grid-cols-2 gap-3">
                    {processSteps[activeStep].details.map((detail, index) => (
                      <div key={index} className="flex items-center space-x-2">
                        <CheckCircle className="w-4 h-4 text-success" />
                        <span className="text-sm text-muted-foreground">{detail}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Navigation */}
                <div className="flex items-center justify-between pt-6">
                  <div className="flex space-x-2">
                    {processSteps.map((_, index) => (
                      <button
                        key={index}
                        onClick={() => setActiveStep(index)}
                        className={`w-3 h-3 rounded-full transition-all duration-300 ${
                          index === activeStep ? 'bg-primary' : 'bg-muted'
                        }`}
                      />
                    ))}
                  </div>
                  
                  <button
                    onClick={() => setActiveStep((prev) => (prev + 1) % processSteps.length)}
                    className="flex items-center space-x-2 text-primary hover:text-primary-light transition-colors"
                  >
                    <span className="text-sm font-medium">Next Step</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          </Card>

          {/* Mobile Timeline */}
          <div className="lg:hidden mt-12 space-y-6">
            {processSteps.map((step, index) => (
              <div 
                key={index}
                className={`flex items-start space-x-4 ${isVisible ? 'animate-slide-in-left' : 'opacity-0'}`}
                style={{ animationDelay: `${index * 0.1}s` }}
              >
                <div className={`w-12 h-12 rounded-full flex items-center justify-center flex-shrink-0 ${
                  index <= activeStep 
                    ? 'gradient-primary text-white' 
                    : 'bg-muted text-muted-foreground'
                }`}>
                  {step.icon}
                </div>
                <div className="space-y-1">
                  <h4 className="font-semibold text-foreground">{step.title}</h4>
                  <p className="text-sm text-muted-foreground">{step.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
};

export default ProcessSection;