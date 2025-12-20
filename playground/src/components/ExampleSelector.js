import React, { useState } from 'react';
import { FaBook, FaChevronDown } from 'react-icons/fa';
import './ExampleSelector.css';
import { EXAMPLES } from '../utils/examples';

function ExampleSelector({ onSelect }) {
  const [isOpen, setIsOpen] = useState(false);

  const handleSelect = (example) => {
    onSelect(example.code);
    setIsOpen(false);
  };

  return (
    <div className="example-selector">
      <button className="btn btn-secondary" onClick={() => setIsOpen(!isOpen)}>
        <FaBook /> Examples <FaChevronDown />
      </button>
      {isOpen && (
        <div className="dropdown">
          {EXAMPLES.map((example, index) => (
            <div 
              key={index} 
              className="dropdown-item"
              onClick={() => handleSelect(example)}
            >
              <div className="example-title">{example.title}</div>
              <div className="example-description">{example.description}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default ExampleSelector;
