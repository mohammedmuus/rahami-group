import { Link } from 'react-router-dom';
import { Leaf, Mail, Phone, MapPin, Facebook, Twitter, Instagram, Linkedin } from 'lucide-react';

const Footer = () => {
  const currentYear = new Date().getFullYear();

  const quickLinks = [
    { name: 'About Us', href: '/about' },
    { name: 'Products', href: '/products' },
    { name: 'Process', href: '/process' },
    { name: 'Contact', href: '/contact' }
  ];

  const products = [
    { name: 'WW 240 Cashews', href: '/products' },
    { name: 'WW 320 Cashews', href: '/products' },
    { name: 'Cashew Pieces', href: '/products' },
    { name: 'Organic Cashews', href: '/products' }
  ];

  const socialLinks = [
    { icon: <Facebook className="w-5 h-5" />, href: '#', name: 'Facebook' },
    { icon: <Twitter className="w-5 h-5" />, href: '#', name: 'Twitter' },
    { icon: <Instagram className="w-5 h-5" />, href: '#', name: 'Instagram' },
    { icon: <Linkedin className="w-5 h-5" />, href: '#', name: 'LinkedIn' }
  ];

  return (
    <footer className="bg-foreground text-background">
      <div className="container mx-auto px-4">
        {/* Main Footer Content */}
        <div className="py-16 grid lg:grid-cols-4 gap-8">
          {/* Company Info */}
          <div className="lg:col-span-1 space-y-6">
            <div className="flex items-center space-x-3">
              <div className="w-12 h-12 rounded-full gradient-primary flex items-center justify-center">
                <img 
                  src="/lovable-uploads/bc585e87-a342-44df-84af-e08001dc6c9b.png" 
                  alt="Logo" 
                  className="w-8 h-8 object-contain filter brightness-0 invert"
                />
              </div>
              <div>
                <h3 className="text-xl font-bold">CashewCorp</h3>
                <p className="text-sm text-muted">Premium Cashew Products</p>
              </div>
            </div>
            
            <p className="text-sm text-muted leading-relaxed">
              Sustainably grown, expertly processed premium cashews connecting 
              local farmers to global markets for over 25 years.
            </p>

            {/* Contact Info */}
            <div className="space-y-3">
              <div className="flex items-center space-x-3">
                <Mail className="w-4 h-4 text-primary" />
                <span className="text-sm">info@cashewcorp.com</span>
              </div>
              <div className="flex items-center space-x-3">
                <Phone className="w-4 h-4 text-primary" />
                <span className="text-sm">+255 759 933 922</span>
              </div>
              <div className="flex items-center space-x-3">
                <MapPin className="w-4 h-4 text-primary" />
                <span className="text-sm">Mtwara, Tanzania</span>
              </div>
            </div>
          </div>

          {/* Quick Links */}
          <div className="space-y-6">
            <h4 className="text-lg font-semibold">Quick Links</h4>
            <ul className="space-y-3">
              {quickLinks.map((link) => (
                <li key={link.name}>
                  <Link 
                    to={link.href}
                    className="text-sm text-muted hover:text-primary transition-colors"
                  >
                    {link.name}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Products */}
          <div className="space-y-6">
            <h4 className="text-lg font-semibold">Our Products</h4>
            <ul className="space-y-3">
              {products.map((product) => (
                <li key={product.name}>
                  <Link 
                    to={product.href}
                    className="text-sm text-muted hover:text-primary transition-colors"
                  >
                    {product.name}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Newsletter & Social */}
          <div className="space-y-6">
            <h4 className="text-lg font-semibold">Stay Connected</h4>
            <p className="text-sm text-muted">
              Follow us for the latest updates on our products and sustainable farming practices.
            </p>
            
            {/* Social Links */}
            <div className="flex space-x-4">
              {socialLinks.map((social) => (
                <a
                  key={social.name}
                  href={social.href}
                  className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center text-primary hover:bg-primary hover:text-white transition-all duration-300"
                  aria-label={social.name}
                >
                  {social.icon}
                </a>
              ))}
            </div>

            {/* Certifications */}
            <div className="space-y-3">
              <h5 className="text-sm font-semibold">Certifications</h5>
              <div className="flex space-x-2 text-xs">
                <span className="px-2 py-1 bg-primary/10 text-primary rounded">Organic</span>
                <span className="px-2 py-1 bg-primary/10 text-primary rounded">Fair Trade</span>
              </div>
              <div className="flex space-x-2 text-xs">
                <span className="px-2 py-1 bg-primary/10 text-primary rounded">ISO Certified</span>
                <span className="px-2 py-1 bg-primary/10 text-primary rounded">Export Quality</span>
              </div>
            </div>
          </div>
        </div>

        {/* Bottom Footer */}
        <div className="py-6 border-t border-gray-800">
          <div className="flex flex-col lg:flex-row justify-between items-center space-y-4 lg:space-y-0">
            <p className="text-sm text-muted">
              © {currentYear} CashewCorp. All rights reserved.
            </p>
            
            <div className="flex items-center space-x-6 text-sm text-muted">
              <a href="#" className="hover:text-primary transition-colors">Privacy Policy</a>
              <a href="#" className="hover:text-primary transition-colors">Terms of Service</a>
              <a href="#" className="hover:text-primary transition-colors">Cookie Policy</a>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;