import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import TextTranslation from './pages/TextTranslation';
import TextToSpeech from './pages/TextToSpeech';
import SpeechToText from './pages/SpeechToText';
import TextSummarization from './pages/TextSummarization';
import ObjectRecognition from './pages/ObjectRecognition';
import FaceDetection from './pages/FaceDetection';
import { Page } from './types';

const App: React.FC = () => {
  const [activePage, setActivePage] = useState<Page>(Page.TextTranslation);

  const renderContent = () => {
    switch (activePage) {
      case Page.TextTranslation:
        return <TextTranslation />;
      case Page.TextToSpeech:
        return <TextToSpeech />;
      case Page.SpeechToText:
        return <SpeechToText />;
      case Page.TextSummarization:
        return <TextSummarization />;
      case Page.ObjectRecognition:
        return <ObjectRecognition />;
   //   case Page.FaceDetection:
    //    return <FaceDetection />;
      default:
        return <TextTranslation />;
    }
  };

  return (
    <div className="flex h-screen bg-slate-800 text-slate-200 font-sans">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />
      <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-slate-900 to-slate-800">
        {renderContent()}
      </main>
    </div>
  );
};

export default App;