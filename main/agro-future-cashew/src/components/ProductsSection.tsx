import { useEffect, useRef, useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowRight, Star, Package, Shield, Award } from 'lucide-react';

const ProductsSection = () => {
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

  const products = [
    {
      name: "WW 240",
      description: "Premium whole cashews, 240 pieces per pound. Perfect for snacking and culinary applications.",
      image: "/lovable-uploads/f2ab4a81-df2a-4c93-8906-49535b402af2.png",
      grade: "Premium",
      features: ["240 pcs/lb", "Whole kernels", "Premium grade", "Export quality"],
      color: "primary"
    },
    {
      name: "WW 320",
      description: "High-quality whole cashews, 320 pieces per pound. Ideal for processing and retail.",
      image: "/lovable-uploads/f2ab4a81-df2a-4c93-8906-49535b402af2.png",
      grade: "Standard",
      features: ["320 pcs/lb", "Whole kernels", "Standard grade", "Consistent quality"],
      color: "accent"
    },
    {
      name: "Cashew Pieces",
      description: "Premium cashew pieces perfect for baking, cooking, and snack mixes.",
      image: "/lovable-uploads/f2ab4a81-df2a-4c93-8906-49535b402af2.png",
      grade: "Premium",
      features: ["Uniform pieces", "Food grade", "Bulk packaging", "Cost effective"],
      color: "success"
    }
  ];

  const certifications = [
    { icon: <Shield className="w-5 h-5" />, name: "Organic Certified" },
    { icon: <Award className="w-5 h-5" />, name: "Fair Trade" },
    { icon: <Package className="w-5 h-5" />, name: "Export Quality" },
    { icon: <Star className="w-5 h-5" />, name: "ISO Certified" }
  ];

  return (
    <section id="products" ref={sectionRef} className="py-20 lg:py-32 bg-secondary/30">
      <div className="container mx-auto px-4">
        {/* Header */}
        <div className={`text-center space-y-4 mb-16 ${isVisible ? 'animate-fade-in' : 'opacity-0'}`}>
          <div className="inline-flex items-center px-4 py-2 bg-primary/10 rounded-full text-primary text-sm font-medium">
            <Package className="w-4 h-4 mr-2" />
            Our Products
          </div>
          
          <h2 className="text-3xl lg:text-5xl font-bold text-foreground">
            Premium 
            <span className="bg-gradient-to-r from-primary to-primary-light bg-clip-text text-transparent">
              {' '}Cashew Products
            </span>
          </h2>
          
          <p className="text-lg text-muted-foreground max-w-3xl mx-auto">
            From farm to package, our cashews undergo rigorous quality control to ensure 
            you receive only the finest products that meet international standards.
          </p>
        </div>

        {/* Products Grid */}
        <div className="grid lg:grid-cols-3 gap-8 mb-16">
          {products.map((product, index) => (
            <Card 
              key={index}
              className={`overflow-hidden group hover:shadow-glow transition-all duration-500 hover:-translate-y-2 gradient-card ${
                isVisible ? 'animate-scale-in' : 'opacity-0'
              }`}
              style={{ animationDelay: `${index * 0.2}s` }}
            >
              {/* Product Image */}
              <div className="relative h-64 overflow-hidden">
                <img 
                  src={product.image}
                  alt={product.name}
                  className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                
                {/* Grade Badge */}
                <Badge 
                  className={`absolute top-4 right-4 ${
                    product.color === 'primary' ? 'bg-primary text-primary-foreground' :
                    product.color === 'accent' ? 'bg-accent text-accent-foreground' :
                    'bg-success text-success-foreground'
                  }`}
                >
                  {product.grade}
                </Badge>
              </div>

              {/* Product Info */}
              <div className="p-6 space-y-4">
                <div>
                  <h3 className="text-xl font-bold text-foreground mb-2">{product.name}</h3>
                  <p className="text-muted-foreground text-sm">{product.description}</p>
                </div>

                {/* Features */}
                <div className="flex flex-wrap gap-2">
                  {product.features.map((feature, idx) => (
                    <Badge key={idx} variant="outline" className="text-xs">
                      {feature}
                    </Badge>
                  ))}
                </div>

                {/* Action Button */}
                <Button 
                  variant="outline" 
                  className="w-full group-hover:gradient-primary group-hover:text-white transition-all duration-300"
                >
                  Learn More
                  <ArrowRight className="ml-2 h-4 w-4 transition-transform group-hover:translate-x-1" />
                </Button>
              </div>
            </Card>
          ))}
        </div>

        {/* Certifications */}
        <div className={`${isVisible ? 'animate-fade-in' : 'opacity-0'}`} style={{ animationDelay: '0.8s' }}>
          <Card className="p-8 gradient-card">
            <div className="text-center space-y-6">
              <h3 className="text-2xl font-bold text-foreground">Quality Certifications</h3>
              <p className="text-muted-foreground">
                Our products meet the highest international standards with comprehensive certifications.
              </p>
              
              <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
                {certifications.map((cert, index) => (
                  <div 
                    key={index}
                    className="flex flex-col items-center space-y-2 p-4 rounded-lg hover:bg-secondary/50 transition-colors"
                  >
                    <div className="w-12 h-12 bg-primary/10 rounded-full flex items-center justify-center text-primary">
                      {cert.icon}
                    </div>
                    <span className="text-sm font-medium text-foreground">{cert.name}</span>
                  </div>
                ))}
              </div>
            </div>
          </Card>
        </div>
      </div>
    </section>
  );
};

export default ProductsSection;