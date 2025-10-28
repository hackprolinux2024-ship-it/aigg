import React, { useState } from 'react';
import { Page } from '../types';
import { TranslateIcon, MicIcon, SoundIcon, SummarizeIcon, ObjectIcon, FaceIcon, MenuIcon, XIcon, LogoIcon } from './icons/Icons';

interface SidebarProps {
  activePage: Page;
  setActivePage: (page: Page) => void;
}

const navItems = [
  { page: Page.TextTranslation, icon: TranslateIcon },
  { page: Page.TextToSpeech, icon: SoundIcon },
  //{ page: Page.SpeechToText, icon: MicIcon },
  { page: Page.TextSummarization, icon: SummarizeIcon },
  { page: Page.ObjectRecognition, icon: ObjectIcon },
  //{ page: Page.FaceDetection, icon: FaceIcon },
];

const Sidebar: React.FC<SidebarProps> = ({ activePage, setActivePage }) => {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const NavContent = () => (
    <nav className="mt-8 space-y-2">
      {navItems.map(({ page, icon: Icon }) => (
        <a
          key={page}
          href="#"
          onClick={(e) => {
            e.preventDefault();
            setActivePage(page);
            setIsMobileMenuOpen(false);
          }}
          className={`flex items-center px-4 py-3 rounded-lg transition-all duration-200 group relative ${
            activePage === page
              ? 'bg-slate-700/50 text-cyan-400'
              : 'text-slate-400 hover:bg-slate-700/50 hover:text-white'
          }`}
        >
          <div className={`absolute left-0 top-0 h-full w-1 rounded-r-full bg-cyan-400 transition-transform duration-300 scale-y-0 group-hover:scale-y-100 ${activePage === page ? 'scale-y-100' : ''}`}></div>
          <Icon className="h-6 w-6 mr-4" />
          <span className="font-medium">{page}</span>
        </a>
      ))}
    </nav>
  );

  return (
    <>
      {/* Mobile Menu Button */}
      <div className="md:hidden fixed top-4 left-4 z-30">
        <button
          onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
          className="p-2 rounded-md bg-slate-900/50 backdrop-blur-sm text-slate-300 hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-cyan-500"
        >
          {isMobileMenuOpen ? <XIcon className="h-6 w-6" /> : <MenuIcon className="h-6 w-6" />}
        </button>
      </div>

      {/* Mobile Sidebar */}
      <div
        className={`fixed inset-0 z-20 transform ${
          isMobileMenuOpen ? 'translate-x-0' : '-translate-x-full'
        } transition-transform duration-300 ease-in-out md:hidden`}
      >
        <div className="bg-slate-900/80 backdrop-blur-lg w-64 min-h-full p-4 border-r border-slate-700">
          <div className="flex items-center justify-center gap-2 mt-12">
            <LogoIcon className="h-8 w-8 text-cyan-400" />
            <h1 className="text-xl font-bold text-white">GG</h1>
          </div>
          <NavContent />
        </div>
        <div className="flex-1" onClick={() => setIsMobileMenuOpen(false)}></div>
      </div>

      {/* Desktop Sidebar */}
      <aside className="hidden md:flex flex-col w-64 bg-slate-900 p-4 shadow-2xl border-r border-slate-700">
        <div className="flex items-center justify-center gap-2 mt-4">
            <LogoIcon className="h-10 w-10 text-cyan-400"/>
            <h1 className="text-2xl font-bold text-white tracking-tighter">GG ia</h1>
        </div>
        <NavContent />
      </aside>
    </>
  );
};

export default Sidebar;