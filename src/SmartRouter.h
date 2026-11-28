
#ifndef __SEMINARSKA_SMARTROUTER_H
#define __SEMINARSKA_SMARTROUTER_H

#include <omnetpp.h>
#include <vector>
#include "Queue.h"

using namespace omnetpp;
using namespace queueing;

class SmartRouter : public cSimpleModule
{
  private:
    std::vector<Queue *> queues;

    int load(int i);
    int bestOfTwo();

  protected:
    virtual void initialize() override;
    virtual void handleMessage(cMessage *msg) override;
};

#endif
