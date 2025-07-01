"use client";

import React from "react";
import { Provider } from "react-redux";
import { store } from "../../store/store";
import AuthProvider from "./AuthProvider";

interface ReduxProviderProps {
  children: React.ReactNode;
}

const ReduxProvider: React.FC<ReduxProviderProps> = ({ children }) => {
  return (
    <Provider store={store}>
      <AuthProvider>{children}</AuthProvider>
    </Provider>
  );
};

export default ReduxProvider;
