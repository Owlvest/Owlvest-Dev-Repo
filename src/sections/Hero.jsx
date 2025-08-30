import React, { useEffect, useState } from 'react';
import { motion, useAnimation } from 'framer-motion';
import { useInView } from 'react-intersection-observer';

const TOTAL_PRESALE = 1_000_000_000;

export default function Hero() {
  const controls = useAnimation();
  const [ref, inView] = useInView({ triggerOnce: true, threshold: 0.2 });

  const [tokensSold, setTokensSold] = useState(650_000_000);
  const [contributors, setContributors] = useState(10000);
  const presaleEnd = new Date('2025-07-01T00:00:00Z');

  useEffect(() => {
    if (inView) controls.start({ opacity: 1, y: 0, scale: 1 });
  }, [controls, inView]);

  useEffect(() => {
    const interval = setInterval(() => {
      setTokensSold(prev => Math.min(prev + Math.floor(Math.random() * 2000), TOTAL_PRESALE));
      setContributors(prev => prev + Math.floor(Math.random() * 3));
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <section
      ref={ref}
      className="flex flex-col justify-center items-center bg-gradient-to-br from-[#120026] via-[#1A0038] to-[#2D0A51] text-center px-6 py-12"
    >
      {/* Hero Content */}
      <div className="w-full max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-10">
        
        {/* Left Column */}
        <div className="md:w-1/2 text-left">
          <h1 className="text-3xl sm:text-5xl font-extrabold text-[#b39ddb] mb-3 leading-snug">
            Owlvest: <span className="text-white">Swipe. Match. Invest.</span>
          </h1>
          <p className="text-base sm:text-lg text-gray-300 mb-3">
            Welcome to Owlvest, where we're revolutionizing startup investing!
          </p>
          <p className="text-sm sm:text-md text-gray-400 leading-relaxed">
            We're building the <strong className="text-white">Tinder for Startup Investing</strong> – powered by <strong className="text-[#00F08F]">$OwlCoin</strong>.<br />
            Discover how we make Web3 investing simple, accessible, and secure for everyone.
          </p>
        </div>

        {/* Right Column */}
        <div className="md:w-1/2 flex justify-center">
          <motion.img
            whileHover={{ scale: 1.05, rotateY: 6, rotateX: 2 }}
            whileTap={{ scale: 0.97 }}
            transition={{ type: 'spring', stiffness: 200, damping: 15 }}
            src="/app_ui/swipeImage.png"
            alt="Swipe"
            className="w-full max-w-sm md:max-w-md lg:max-w-lg rounded-xl shadow-xl"
          />
        </div>
      </div>

      {/* Custom Styles */}
      <style>{`
        .text-glow {
          text-shadow: 0 0 6px rgba(0, 255, 160, 0.6), 0 0 12px rgba(0, 255, 160, 0.4);
        }
        .glow-button {
          box-shadow: 0 0 10px rgba(0, 255, 160, 0.4), 0 0 20px rgba(0, 255, 160, 0.3);
        }
        .glow-button:hover {
          box-shadow: 0 0 14px rgba(0, 255, 160, 0.6), 0 0 24px rgba(0, 255, 160, 0.5);
        }
      `}</style>
    </section>
  );
}
