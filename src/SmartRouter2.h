#ifndef __SEMINARSKA1_SMARTROUTER_H
#define __SEMINARSKA1_SMARTROUTER_H

#include <omnetpp.h>

using namespace omnetpp;

class SmartRouter2 : public cSimpleModule
{
  protected:
    virtual void handleMessage(cMessage *msg) override;
};

#endif
